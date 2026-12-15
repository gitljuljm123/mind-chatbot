import json
import unittest
from collections import Counter
from unittest.mock import patch

import numpy as np

from backend.nlp import embeddings as e
from backend.nlp.topics import DIRECTORY
from backend.services import recommendations as rec
from backend.services.language_analysis import analyze_text
from scripts.evaluate_topics import rows


class SemanticTests(unittest.TestCase):
    def test_prelabelled_splits(self):
        topics = json.loads((DIRECTORY / "topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics), 8)
        self.assertTrue(all(10 <= len(t["examples"]) <= 15 for t in topics))
        counts = Counter(r["label"] for r in rows("eval"))
        self.assertEqual(set(counts), {t["name"] for t in topics})
        self.assertGreaterEqual(min(counts.values()), 5)
        texts = [s for t in topics for s in t["examples"]]
        texts.extend(r["text"] for name in ("dev", "eval") for r in rows(name))
        self.assertEqual(len(texts), len(set(texts)))

    def test_weights_missing_and_clipping(self):
        self.assertEqual(rec.combine(.99, None, None).score, 1)
        self.assertEqual(rec.combine(.3, None, None).score, 0)
        self.assertAlmostEqual(rec.combine(.86, 1, 0).score, .55)
        self.assertAlmostEqual(rec.combine(.86, 1, None).score, .55 / .85)
        self.assertAlmostEqual(rec.combine(.86, None, 1).score, .45 / .75)

    def test_missing_and_failure_do_not_break_analysis(self):
        for options in ({"return_value": None}, {"side_effect": OSError("DLL")}):
            with patch.object(rec, "get_encoder", **options):
                data = analyze_text("오늘 정말 기뻐요.")
                self.assertTrue(data.morphology)
                self.assertTrue(data.emotion_lexicon)
                self.assertIsNone(data.modules["embeddings"])
                self.assertIsNone(data.topic_classification)
                self.assertIsNone(data.test_recommendation.test_id)
                self.assertTrue(data.test_recommendation.hold_reason)

    def test_crisis_blocks_even_explicit_requests(self):
        for s in ("죽 고 싶어", "자해할 것 같아", "목숨을 끊고 싶어", "살고 싶지 않아", "자살을 생각해"):
            decision = rec.recommend(s + " 테스트 추천", None, None, set(), (), [])
            self.assertIsNone(decision.test_id)
            self.assertIn("위기", decision.hold_reason)


@unittest.skipUnless((e.MODEL_DIR / "model.onnx").is_file(), "로컬 E5 파일이 없습니다.")
class LocalE5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoder = e.get_encoder()

    def test_batch_norm_and_similarity(self):
        self.assertIsNotNone(self.encoder)
        self.assertIs(self.encoder, e.get_encoder())
        text = "중간고사 공부 때문에 밤을 새웠어요."
        vectors = self.encoder.encode([text, "시험 준비로 밤새 공부했어요.", "바다에서 수영하고 싶다."])
        self.assertEqual(vectors.shape, (3, 384))
        np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)
        np.testing.assert_allclose(vectors[0], self.encoder.query(text), atol=1e-5)
        self.assertGreater(e.cosine(vectors[0], vectors[1]), e.cosine(vectors[0], vectors[2]))

    def test_public_search_and_reuse(self):
        index = e.SemanticIndex(self.encoder, ["시험 공부와 학업", "휴가와 해변 여행"])
        q = self.encoder.query("여름 휴가에 해변으로 여행 가고 싶어요")
        self.assertEqual(index.search(q, 1)[0][0], 1)
        self.assertIs(rec._topics(self.encoder), rec._topics(self.encoder))
        self.assertIs(rec._catalog(self.encoder), rec._catalog(self.encoder))

    def test_each_topic(self):
        index = rec._topics(self.encoder)
        for row in rows("dev")[1:16:2]:
            result = index.classify(self.encoder.query(row["text"]))
            self.assertEqual(len(result.scores), 8)
            self.assertEqual(len(result.top3), 3)
            self.assertEqual(result.primary, row["label"])

    def test_reason_and_hold(self):
        tests, index = rec._catalog(self.encoder)
        self.assertEqual(len(tests), 7)
        self.assertEqual(index.matrix.shape, (7, 384))
        text = "걱정이 많아서 마음이 너무 무거워요"
        item = analyze_text(text).test_recommendation
        self.assertEqual(item.title, "지금 내 마음의 감정 카드")
        self.assertIn("불안", item.reason)
        self.assertAlmostEqual(sum(item.weights.values()), 1)
        self.assertIsNone(analyze_text(text, during_test=True).test_recommendation.test_id)
        self.assertTrue(analyze_text("추천은 하지 말아줘. " + text).test_recommendation.declined)
        for s in ("안녕하세요", "오늘 점심이 맛있어서 행복해요", "어제는 슬펐어요",
                  "친구가 슬프대요", "나는 슬프지 않아요", "저녁에 라면 끓여 먹었어"):
            item = analyze_text(s).test_recommendation
            self.assertIsNone(item.test_id, s)
            self.assertTrue(item.hold_reason)
        self.assertIsNone(analyze_text("안녕하세요").topic_classification.primary)

    def test_catalog_failure_isolated(self):
        with patch.object(rec, "_catalog", side_effect=ValueError("private_path")):
            data = analyze_text("걱정이 많아서 마음이 너무 무거워요")
            self.assertEqual(data.topic_classification.primary, "감정·스트레스")
            self.assertIsNone(data.test_recommendation.test_id)
            self.assertNotIn("private_path", data.model_dump_json())
