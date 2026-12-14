"""Offline regression tests. OpenAI uses only a local mock transport."""
import json
import os
import re
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, Mock, patch

import httpx2
import openai

from backend import config
from backend.chatbot import openai_chat as ai
from backend.chatbot.budget import Budget
from backend.nlp.embeddings import MODEL_DIR, get_encoder
from backend.rag import retrieval
from backend.schemas.chat import ChatRequest
from backend.services.chat import reply_to
from backend.services.language_analysis import analyze_text

SAMPLE = "감정이 복잡해서 뭐가 슬픈지 모르겠어요"


class RetrievalTests(unittest.TestCase):
    def test_source_metadata(self):
        notes = retrieval.load_notes()
        self.assertEqual(len(notes), 36)
        self.assertEqual(len({n.official_url for n in notes.values()}), 15)
        self.assertEqual(list(Counter(n.approach for n in notes.values()).values()), [6] * 6)
        self.assertTrue(all(n.is_synthetic_example for n in notes.values()))
        sources = (config.ROOT_DIR / "docs/PSYCHOLOGY_SOURCES.md").read_text(encoding="utf-8")
        rows = [[cell.strip() for cell in line.split("|")[1:-1]] for line in sources.splitlines()
                if line.startswith("| ")]
        references = {r[0]: r for r in rows if re.fullmatch(r"R\d+", r[0])}
        mapping = {r[1].strip("`"): r[-1] for r in rows if len(r) == 4 and r[1].startswith("`")}
        self.assertEqual(set(mapping), set(notes))
        for key, note in notes.items():
            source = references[mapping[key]]
            self.assertEqual(str(note.official_url), source[6])
            self.assertEqual(note.source_title, source[5])
            self.assertEqual(note.author_or_institution, source[2])

    def test_invalid_data_and_duplicate_ids(self):
        row = next(iter(retrieval.load_notes().values())).model_dump(mode="json")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "notes.json"
            for rows in ([row, row], [{**row, "is_synthetic_example": False}],
                         [{**row, "official_url": "javascript:alert(1)"}], []):
                path.write_text(json.dumps(rows), encoding="utf-8")
                with self.assertRaises(ValueError):
                    retrieval.load_notes(path)
        with patch.object(retrieval, "_index", side_effect=ValueError("private")):
            result = retrieval.retrieve(SAMPLE, None, None)
            self.assertEqual(result.status, "unavailable")
            self.assertNotIn("private", result.model_dump_json())

    @unittest.skipUnless((MODEL_DIR / "model.onnx").is_file(), "E5 파일 없음")
    def test_real_retrieval_and_one_query(self):
        encoder = get_encoder()
        with patch.object(encoder, "query", wraps=encoder.query) as query:
            data = analyze_text(SAMPLE)
            query.assert_called_once_with(SAMPLE)
        result = data.rag_retrieval
        self.assertEqual(len(result.matches), 3)
        self.assertEqual(result.matches[0].id, "er_emotion_needs")
        self.assertEqual(data.modules["rag_retrieval"], "e5")
        for hit in result.matches:
            self.assertEqual(hit.url, str(retrieval.load_notes()[hit.id].official_url))
        self.assertIs(retrieval._index(encoder), retrieval._index(encoder))
        self.assertEqual(analyze_text("오늘 점심은 김치찌개 먹었어").rag_retrieval.status, "no_match")
        for skipped in (analyze_text("안녕하세요"), analyze_text(SAMPLE, during_test=True)):
            self.assertEqual(skipped.rag_retrieval.status, "skipped")
            self.assertIsNone(skipped.modules["rag_retrieval"])
            self.assertIsNone(skipped.modules["test_recommendation"])
        offline = ai.make_input(ChatRequest(message=SAMPLE), data)
        self.assertIn("창작 예시", offline)
        self.assertIn("er_emotion_needs", offline)
        self.assertNotIn("emotion_fusion", offline)
        self.assertNotIn("cosine", offline)
        self.assertEqual(json.loads(offline)["대화 단서"]["주제 후보"], data.topic_classification.primary)
        self.assertNotIn("test_recommendation", offline)

    def test_two_references_or_abstain(self):
        notes = tuple(retrieval.load_notes().values())
        index = Mock()
        with patch.object(retrieval, "_index", return_value=(notes, index)):
            for scores, expected in [([.873, .861, .850], 2), ([.89, .859, .858], 0),
                                     ([.861, .860, .859], 0)]:
                index.search.return_value = list(enumerate(scores))
                result = retrieval.retrieve(SAMPLE, None, None)
                self.assertEqual(len(result.matches), expected)
                self.assertEqual(len(retrieval.prompt_notes(result)), expected)
                self.assertEqual(result.status, "matched" if expected else "no_match")

    def test_hints_use_only_confirmed_overlap(self):
        from backend.schemas.language import EmotionFusion
        data = analyze_text("전혀 슬프지 않아요.")
        request = ChatRequest(message=data.text)
        self.assertNotIn("감정 후보", json.loads(ai.make_input(request, data))["대화 단서"])
        data.emotion_fusion = EmotionFusion(comparison="overlap", candidates=["지침", "불안"],
                                            matched=["지침"], mixed=True, reasons=[], summary="")
        hints = json.loads(ai.make_input(request, data))["대화 단서"]
        self.assertEqual(hints["감정 후보"], ["지침"])


class ChatTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"OPENAI_API_KEY": "offline-only"}))
        self.enterContext(patch.multiple(config, CHAT_MODE="openai", OPENAI_MODEL="gpt-6-luna",
                                         REQUEST_LIMIT=2, TOKEN_LIMIT=30000, PROCESS_LIMIT=4,
                                         OUTPUT_LIMIT=256, PROCESS_USD=Decimal("0.10"),
                                         INPUT_RATE=Decimal("0.125"), OUTPUT_RATE=Decimal("0.50")))
        self.limits = Budget()
        self.enterContext(patch.object(ai, "budget", self.limits))
        self.session = self.limits.create()
        self.request = ChatRequest(message="그때 이야기예요. 010-1234-5678", session=self.session,
                                   context=[{"user": "면접이 걱정돼요. test@example.com",
                                             "assistant": "어떤 부분이 걱정되세요?"}])

    async def test_offline_sdk_request_and_history(self):
        sent = []
        def respond(req):
            sent.append(json.loads(req.content))
            return httpx2.Response(200, json={
                "id": "resp_mock", "object": "response", "created_at": 1, "status": "completed",
                "model": "gpt-6-luna", "output": [{"id": "msg_mock", "type": "message",
                "role": "assistant", "status": "completed", "content": [
                    {"type": "output_text", "text": "면접 이야기였군요. 천천히 말씀해 주세요.", "annotations": []}]}],
                "usage": {"input_tokens": 180, "output_tokens": 20, "total_tokens": 200}})
        sdk = openai.AsyncOpenAI
        def isolated(**kwargs):
            self.assertEqual(kwargs["max_retries"], 0)
            return sdk(http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(respond)), **kwargs)
        with patch.object(openai, "AsyncOpenAI", side_effect=isolated):
            result = await reply_to(self.request, None)
        self.assertEqual(result.mode, "openai")
        self.assertIn("면접", result.reply)
        self.assertEqual(len(sent), 1)
        self.assertFalse(sent[0]["store"])
        self.assertEqual(sent[0]["reasoning"], {"effort": "none"})
        self.assertEqual(sent[0]["max_output_tokens"], 256)
        self.assertIn("면접", sent[0]["input"])
        self.assertNotIn("010-", sent[0]["input"])
        self.assertNotIn("@example", sent[0]["input"])
        self.assertEqual(self.limits.sessions[self.session].tokens, 200)
        self.assertEqual(self.limits.cost, Decimal("0.0000325"))
        self.assertEqual(self.limits.summary(self.session).estimated_usd, Decimal("0.000033"))

    async def test_safety_overrides_paid_and_development(self):
        with patch.object(ai, "_send", new_callable=AsyncMock) as send:
            for session in (None, self.session):
                result = await reply_to(ChatRequest(message="죽고 싶어요", session=session), None)
                self.assertEqual(result.mode, "safety")
                self.assertIn("안전", result.reply)
            send.assert_not_awaited()

    async def test_opt_in_and_no_key(self):
        with patch.object(ai, "_send", new_callable=AsyncMock) as send:
            self.assertEqual((await reply_to(ChatRequest(message="안녕"), None)).mode, "development")
            with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
                self.assertFalse(ai.enabled())
                self.assertEqual((await reply_to(self.request, None)).mode, "fallback")
            send.assert_not_awaited()

    async def test_failure_is_sanitized_and_no_retry(self):
        quota = RuntimeError("private")
        quota.status_code = 429
        with patch.object(ai, "_send", side_effect=[TimeoutError("private"), quota]) as send:
            timeout = await reply_to(self.request, None)
            limited = await reply_to(self.request, None)
            capped = await reply_to(self.request, None)
            self.assertIn("시간", timeout.reply)
            self.assertIn("잔액", limited.reply)
            self.assertIn("세션", capped.reply)
            self.assertNotIn("private", timeout.reply + limited.reply)
            self.assertEqual(send.await_count, 2)

    async def test_output_failure_and_missing_usage(self):
        from types import SimpleNamespace
        with patch.object(ai, "_send", return_value=SimpleNamespace(
                status="completed", output_text="검사 결과 92점", usage=None)):
            self.assertEqual((await reply_to(self.request, None)).mode, "fallback")
            self.assertGreater(self.limits.sessions[self.session].tokens, 256)

    async def test_budget_across_sessions_and_unknown_usage(self):
        with patch.object(config, "PROCESS_USD", Decimal("0.000001")), patch.object(ai, "_send") as send:
            self.assertEqual((await reply_to(self.request, None)).mode, "fallback")
            send.assert_not_awaited()
            self.assertEqual(self.limits.requests, 0)
        with patch.object(ai, "_send", side_effect=TimeoutError()):
            await reply_to(self.request, None)
        self.assertGreater(self.limits.cost, 0)
        with patch.object(config, "PROCESS_USD", self.limits.cost):
            self.assertFalse(self.limits.reserve(self.limits.create(), 10))
        self.assertFalse(self.limits.sessions[self.session].busy)
        self.limits.sessions[self.session].expires = 0
        self.assertIsNone(self.limits.summary(self.session))
        self.assertFalse(self.limits.reserve(self.session, 1))

    async def test_incomplete_unsafe_and_private_output(self):
        from types import SimpleNamespace
        with patch.object(config, "REQUEST_LIMIT", 10):
            for reply in ("우울증입니다.", "출처를 참고하세요.", "er_emotion_needs", "offline-only", ""):
                result = SimpleNamespace(status="completed", output_text=reply, usage=None)
                with patch.object(ai, "_send", return_value=result):
                    answer = await reply_to(self.request, None)
                    self.assertEqual(answer.mode, "fallback")
                    if reply:
                        self.assertNotIn(reply, answer.reply)
            result = SimpleNamespace(status="incomplete", output_text="작성 중", usage=None)
            with patch.object(ai, "_send", return_value=result):
                self.assertEqual((await reply_to(self.request, None)).mode, "fallback")

    def test_token_session_and_process_caps(self):
        other = self.limits.create()
        self.assertFalse(self.limits.reserve("unknown", 1))
        self.assertFalse(self.limits.reserve(other, 30001))
        self.assertTrue(self.limits.reserve(self.session, 500))
        self.assertFalse(self.limits.reserve(self.session, 10))
        self.limits.finish(self.session, 500, 300)
        self.assertFalse(self.limits.reserve(self.session, 29701))
        self.assertTrue(self.limits.reserve(other, 29701))
        with patch.object(config, "PROCESS_LIMIT", 2):
            self.assertFalse(self.limits.reserve(self.limits.create(), 1))
