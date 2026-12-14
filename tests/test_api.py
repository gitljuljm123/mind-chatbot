"""추가 HTTP 클라이언트 패키지 없이 실제 로컬 서버를 검사한다."""

import json
import socket
import time
import unittest
from http.client import HTTPConnection
from threading import Thread
from unittest.mock import patch

import uvicorn

from backend import config
from backend.main import app


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sock = socket.socket()
        cls.addClassCleanup(sock.close)
        sock.bind(("127.0.0.1", 0))
        cls.port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError("로컬 테스트 서버를 시작하지 못했습니다.")
            time.sleep(0.02)

    def request(self, path, payload=None):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=60)
        try:
            if payload is None:
                conn.request("GET", path)
            else:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                conn.request("POST", path, body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_health(self):
        status, body = self.request("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

    def test_public_config(self):
        status, body = self.request("/api/config")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {
            "name": config.APP_NAME,
            "greeting": config.GREETING,
            "message_limit": config.MESSAGE_LIMIT,
        })

    def test_development_chat(self):
        text = "오늘은 산책을 했어요 🌿"
        status, body = self.request("/api/chat", {"message": text})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(set(data), {"mode", "reply"})
        self.assertEqual(data["mode"], "development")
        self.assertTrue(data["reply"].strip())
        self.assertNotIn(text, data["reply"])

    def test_message_limit(self):
        message = "가" * config.MESSAGE_LIMIT
        self.assertEqual(self.request("/api/chat", {"message": message})[0], 200)
        self.assertEqual(self.request("/api/chat", {"message": message + "나"})[0], 422)

    def test_invalid_chat(self):
        for payload in ({}, {"message": "  \n "}, {"message": 123}, {"message": "안녕", "history": []}):
            with self.subTest(payload=payload):
                self.assertEqual(self.request("/api/chat", payload)[0], 422)

    def test_static_files(self):
        status, body = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b'id="chat-form"', body)
        for path in ("css/style.css", "js/chat.js", "assets/icons/mark.svg", "assets/images/sprout.svg"):
            with self.subTest(path=path):
                self.assertEqual(self.request(f"/static/{path}")[0], 200)

    def test_private_files(self):
        for path in ("/.env", "/.env.example", "/backend/main.py", "/static/../.env.example",
                     "/static/../backend/main.py", "/data/tests/free_hour.json",
                     "/models/emotion_svm.joblib", "/data/training/raw/kote/train.tsv",
                     "/data/training/processed/emotion_svm.local.json"):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)

    def test_list_tests_excludes_scoring_rules(self):
        status, body = self.request("/api/tests")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(len(data["categories"]), 7)
        self.assertEqual({item["type"] for item in data["tests"]}, {
            "score", "single_choice", "image_choice", "emotion_card", "free_text",
        })
        for item in data["tests"]:
            self.assertNotIn("ranges", item)
            self.assertNotIn("results", item)
            for question in item["questions"]:
                for option in question["choices"]:
                    self.assertLessEqual(option.keys(), {"text", "image", "description"})

    def test_answer_endpoint(self):
        path = "/api/tests/rest_habits/answer"
        previous = []
        for question_id, text in (("break", "1번"), ("space", "네"), ("finish", "이틀")):
            answer = {"question_id": question_id, "text": text}
            status, body = self.request(path, {"previous": previous, "answer": answer})
            self.assertEqual(status, 200)
            data = json.loads(body)
            if question_id != "finish":
                self.assertIsNone(data["result"])
            previous.append(data["answer"])
        self.assertEqual(data["result"]["score"], 3)
        self.assertEqual(data["result"]["sections"][0]["title"], "내게 맞는 쉼을 찾아가는 중")

    def test_reject_extra_and_invalid_submissions(self):
        choice = {"question_id": "activity", "numbers": [1]}
        payloads = [
            {}, {"answer": choice, "score": 50}, {"answer": choice, "result_id": "rest"},
            {"answer": {**choice, "score": 100}}, {"answer": {**choice, "result_id": "walk"}},
            {"answer": {**choice, "text": "산책"}}, {"answer": {"question_id": "activity"}},
            {"previous": [choice], "answer": choice},
            *({"answer": {**choice, "numbers": n}} for n in ([], [0], [True], ["1"], [1, 1], [4])),
            *({"answer": {"question_id": "activity", "text": t}}
              for t in ("  ", "가" * 2001, "산책 또는 휴식")),
        ]
        for payload in payloads:
            with self.subTest(keys=payload.keys()):
                status, _ = self.request("/api/tests/free_hour/answer", payload)
                self.assertEqual(status, 422)
        status, _ = self.request("/api/tests/unknown/answer", {"answer": choice})
        self.assertEqual(status, 404)

    def test_previous_answers_are_revalidated(self):
        for previous in ({"question_id": "break", "numbers": [9]},
                         {"question_id": "break", "numbers": [1], "score": 88}):
            status, _ = self.request("/api/tests/rest_habits/answer", {
                "previous": [previous], "answer": {"question_id": "space", "numbers": [1]},
            })
            self.assertEqual(status, 422)

    def test_catalog_failure_keeps_chat_available(self):
        from backend.api import psychology_tests

        psychology_tests._catalog.cache_clear()
        with patch.object(psychology_tests, "load_tests", side_effect=ValueError("private_path")):
            status, body = self.request("/api/tests")
            self.assertEqual(status, 503)
            self.assertNotIn(b"private_path", body)
            self.assertEqual(self.request("/api/chat", {"message": "안녕하세요"})[0], 200)
        self.assertEqual(self.request("/api/tests")[0], 200)

    @patch("backend.nlp.classification.load_emotion_model", return_value=None)
    def test_language_api(self, _missing):
        text = "  요즘 취업 준비가 너무 힘들어요.  "
        status, body = self.request("/api/analyze", {"text": text})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["text"], text)
        self.assertEqual(data["sentences"][0]["start"], 2)
        self.assertEqual(data["morphology"][0]["form"], "요즘")
        self.assertIn("힘들다", data["keywords"])
        self.assertEqual(data["linguistic_expressions"][-1]["target"], "힘들다")
        self.assertIsNone(data["modules"]["emotion_classification"])
        self.assertIsNone(data["emotion_classification"])

    @unittest.skipUnless(config.MODEL_PATH.is_file(), "로컬 학습 모델이 없습니다.")
    def test_emotion_api_contract_and_opt_in(self):
        text = "기쁘지만 한편으로는 걱정돼요."
        status, body = self.request("/api/analyze", {"text": text})
        self.assertEqual(status, 200)
        data = json.loads(body)
        emotion = data["emotion_classification"]
        self.assertEqual(data["modules"]["emotion_classification"], emotion["model"])
        self.assertIn("LinearSVC", emotion["method"])
        self.assertEqual(len(emotion["scores"]), 44)
        for path, payload in [
            ("/api/chat?analyze=true", {"message": text}),
            ("/api/tests/woodland_house/answer?analyze=true",
             {"answer": {"question_id": "outside", "text": text}}),
        ]:
            status, body = self.request(path, payload)
            self.assertEqual(status, 200)
            for key in ("emotion_classification", "emotion_lexicon", "emotion_context", "emotion_fusion"):
                self.assertEqual(json.loads(body)["analysis"][key], data[key])

    @unittest.skipUnless((config.ROOT_DIR / ".cache/multilingual-e5-small/model.onnx").is_file(),
                         "로컬 E5 파일이 없습니다.")
    def test_semantic_api(self):
        text = "주말에 시간이 남으면 뭘 하며 쉴까"
        status, body = self.request("/api/analyze", {"text": text})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["modules"]["embeddings"], "intfloat/multilingual-e5-small")
        self.assertEqual(data["topic_classification"]["primary"], "일상·여가")
        self.assertEqual(data["test_recommendation"]["title"], "나에게 한 시간이 생긴다면")
        self.assertNotIn("vector", data)
        status, body = self.request("/api/tests/woodland_house/answer?analyze=true",
                                    {"answer": {"question_id": "outside", "text": text}})
        self.assertEqual(status, 200)
        self.assertIsNone(json.loads(body)["analysis"]["test_recommendation"]["test_id"])

    def test_invalid_language_requests(self):
        for payload in ({}, {"text": ""}, {"text": " \n  "}, {"text": 1}, {"text": None},
                        {"text": "가" * 2001}, {"text": "문장", "extra": True}):
            with self.subTest(keys=payload.keys()):
                self.assertEqual(self.request("/api/analyze", payload)[0], 422)

    def test_chat_opt_in_and_number_skip(self):
        path = "/api/chat?analyze=true"
        status, body = self.request(path, {"message": "오늘 정말 행복해요."})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["mode"], "development")
        self.assertIn("행복하다", data["analysis"]["keywords"])
        self.assertIsNone(json.loads(self.request(path, {"message": "1번"})[1])["analysis"])

    def test_opt_in_only_analyzes_current_free_text(self):
        from backend.nlp.morphology import analyzer

        with patch.object(analyzer, "analyze", wraps=analyzer.analyze) as run:
            path = "/api/tests/woodland_house/answer?analyze=true"
            payload = {"previous": [{"question_id": "outside", "text": "작은 집이에요."}],
                       "answer": {"question_id": "window", "text": "빛이 보여요."}}
            status, body = self.request(path, payload)
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body)["analysis"]["text"], "빛이 보여요.")
            for answer in ({"numbers": [1]}, {"text": "1번"}):
                status, body = self.request("/api/tests/free_hour/answer?analyze=true", {
                    "answer": {"question_id": "activity", **answer}
                })
                self.assertEqual(status, 200)
                self.assertNotIn("analysis", json.loads(body))
            run.assert_called_once_with("빛이 보여요.")
