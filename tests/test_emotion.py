"""원문을 출력하거나 재학습하지 않고 분할, 로딩, 점수와 서비스 계약을 확인한다."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.config import KOTE_DIR, MODEL_PATH
from backend.nlp import classification as clf
from backend.nlp.emotion_features import emotion_features, group_mapping, label_names
from backend.nlp.morphology import analyzer
from backend.services.language_analysis import analyze_text
from scripts.kote import check_readme, read_splits


class EmotionTests(unittest.TestCase):
    def setUp(self):
        self.names = label_names()
        self.groups = group_mapping(self.names)
        self.model = clf.EmotionModel("unit", None, None, self.names, self.groups)

    def test_ids_and_groups(self):
        self.assertEqual(len(self.groups), 44)
        self.assertEqual(self.names[24], "없음")
        self.assertEqual(self.groups["없음"], "감정 없음")
        self.assertTrue({"중립", "외로움"}.isdisjoint(self.groups.values()))
        with patch("backend.nlp.emotion_features.json.loads", return_value={"나": self.names}):
            with self.assertRaises(ValueError):
                group_mapping(self.names)
        with patch("backend.nlp.emotion_features.json.loads", return_value={"가": ["행복", "행복"]}):
            with self.assertRaises(ValueError):
                group_mapping(self.names)

    def test_features_repetition_negation_symbols(self):
        tokens = analyzer.tokenize("정말 정말 행복해요! 전혀 슬프지 않아요 ㅠㅠ")
        features = emotion_features(tokens).split()
        self.assertEqual(features.count("정말/MAG"), 2)
        for value in ("행복/NNG", "!/SF", "전혀/MAG", "슬프다/VA", "지/EC", "않다/VX", "ㅠㅠ/SW"):
            self.assertIn(value, features)

    def test_abstain_at_zero_and_negative_margins(self):
        data = self.model.interpret([0.0] + [-0.01] * 43)
        self.assertTrue(data.abstained)
        self.assertEqual(data.abstention_reason, "no_positive_scores")
        self.assertFalse(data.no_emotion)
        self.assertEqual((data.labels, data.groups), ([], []))
        self.assertEqual(len(data.scores), 44)

    def test_empty_vector_abstains_even_with_positive_intercept(self):
        values = [-1.0] * 44
        values[24] = 0.3
        result = self.model.interpret(values, has_features=False)
        self.assertEqual(result.abstention_reason, "no_features")
        self.assertTrue(result.abstained)
        self.assertFalse(result.no_emotion)
        self.assertEqual(result.labels, [])
        self.assertEqual(result.scores[0].score, 0.3)

    def test_none_is_independent_and_groups_are_unique(self):
        values = [-1.0] * 44
        values[24] = 0.2
        data = self.model.interpret(values)
        self.assertTrue(data.no_emotion)
        self.assertFalse(data.abstained)
        self.assertEqual(data.labels, ["없음"])
        values[42], values[40] = 1.27, 0.1
        data = self.model.interpret(values)
        self.assertTrue(data.no_emotion)
        self.assertEqual(data.labels, ["기쁨", "없음", "행복"])
        self.assertEqual(data.groups, ["기쁨", "감정 없음"])
        self.assertEqual(data.scores[0].score, 1.27)

    def test_missing_model_keeps_analysis(self):
        with TemporaryDirectory() as temp, patch.object(clf, "MODEL_PATH", Path(temp) / "missing"):
            clf.load_emotion_model.cache_clear()
            self.addCleanup(clf.load_emotion_model.cache_clear)
            data = analyze_text("너무 힘들어요.")
            self.assertIsNone(data.emotion_classification)
            self.assertIsNone(data.modules["emotion_classification"])
            self.assertIn("힘들다", data.keywords)
            self.assertEqual(data.linguistic_expressions[0].type, "intensifier")

    def test_unverified_model_never_deserialized(self):
        with TemporaryDirectory() as temp, patch("joblib.load") as deserialize:
            model = Path(temp) / "local.joblib"
            receipt = Path(temp) / "receipt.json"
            model.write_bytes(b"changed")
            receipt.write_text(json.dumps({"sha256": "0" * 64}), encoding="utf-8")
            with patch.object(clf, "MODEL_PATH", model), patch.object(clf, "MODEL_RECEIPT", receipt):
                clf.load_emotion_model.cache_clear()
                self.addCleanup(clf.load_emotion_model.cache_clear)
                with self.assertLogs(clf.__name__, level="WARNING"):
                    self.assertIsNone(clf.load_emotion_model())
                deserialize.assert_not_called()

    @unittest.skipUnless(MODEL_PATH.is_file(), "로컬 학습 모델이 없습니다.")
    def test_trained_model_reuse_and_decisions(self):
        model = clf.load_emotion_model()
        self.assertIsNotNone(model)
        self.assertIs(model, clf.load_emotion_model())
        text = "전혀 슬프지 않아요."
        with patch.object(analyzer, "analyze", wraps=analyzer.analyze) as analyze:
            data = analyze_text(text)
            analyze.assert_called_once_with(text)
        emotion = data.emotion_classification
        x = model.vectorizer.transform([emotion_features(data.morphology)])
        active = model.classifier.predict(x).nonzero()[1].tolist()
        self.assertEqual(set(emotion.labels), {self.names[i] for i in active})
        margins = model.classifier.decision_function(x)[0]
        self.assertEqual({item.id: item.score for item in emotion.scores}, dict(enumerate(margins)))
        self.assertEqual(emotion.abstained, not active)
        self.assertEqual(emotion.no_emotion, 24 in active)
        self.assertEqual(data.modules["emotion_lexicon"], "maeum_v1")
        self.assertEqual(bool(data.modules["topic_classification"]), data.topic_classification is not None)


class KoteTests(unittest.TestCase):
    @unittest.skipUnless((KOTE_DIR / "train.tsv").is_file(), "로컬 KOTE가 없습니다.")
    def test_original_splits_and_mapping(self):
        names = label_names()
        check_readme(KOTE_DIR, names)
        splits = read_splits(KOTE_DIR, names)
        self.assertEqual([len(s.texts) for s in splits.values()], [40000, 5000, 5000])
        self.assertEqual([len(s.clean_indices) for s in splits.values()], [40000, 4999, 5000])
        self.assertEqual(splits["train"].stats["none_with_others"], 6261)
        seen = set()
        for data in splits.values():
            normalized = {" ".join(data.texts[i].split()) for i in data.clean_indices}
            self.assertTrue(normalized.isdisjoint(seen))
            seen.update(normalized)

    def test_bad_rows_fail_without_echoing_text(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "train.tsv"
            for row in ("3\t문장\t44", "3\t \t1", "3\t문장\t0,0", "3\t문장\t", "3\t문장"):
                path.write_text(row, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "1행"):
                    read_splits(path.parent, label_names())
