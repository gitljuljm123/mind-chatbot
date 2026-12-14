import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.nlp import emotion_lexicon as lex
from backend.nlp.classification import classify_emotion
from backend.nlp.emotion_context import rules
from backend.nlp.emotion_fusion import mapping
from backend.nlp.morphology import analyzer
from backend.services.language_analysis import analyze_text


class LexiconTests(unittest.TestCase):
    def test_all_supplied_checks(self):
        cases = json.loads((lex.ROOT / "checks.json").read_text(encoding="utf8"))
        self.assertEqual(len(cases), 37)
        for case in cases:
            with self.subTest(text=case["text"]):
                data = analyze_text(case["text"])
                pairs = list(zip(data.emotion_lexicon, data.emotion_context, strict=True))
                self.assertCountEqual([h.term for h, _ in pairs], case["terms"])
                for term, flag in case["flags"]:
                    self.assertTrue(any(h.term == term and flag in ctx.flags for h, ctx in pairs))

    def test_mapping_and_index_reuse(self):
        dictionary = lex.dictionary()
        self.assertEqual(set(mapping()), set(dictionary.names))
        self.assertFalse(mapping()["lonely"])
        self.assertNotIn("없음", sum(mapping().values(), []))
        with patch.object(analyzer, "analyze", wraps=analyzer.analyze) as run:
            data = analyze_text("요즘 너무 외로워요.")
            run.assert_called_once_with(data.text)
        self.assertIs(dictionary, lex.dictionary())
        self.assertIn("외로움", data.emotion_fusion.candidates)

    def test_longest_span_and_morphology(self):
        data = analyze_text("  🌱 마음이 무거워요. 마음이 무거워요.")
        self.assertEqual(len(data.emotion_lexicon), 2)
        for h in data.emotion_lexicon:
            self.assertEqual(h.term, "마음이 무겁다")
            self.assertEqual(h.text, data.text[h.start:h.start+h.length])
            self.assertEqual(h.start, data.morphology[h.token_indices[0]].start)
            self.assertEqual(h.kind, "phrase")
            self.assertGreater(len(h.labels), 1)
        self.assertFalse(analyze_text("마음이 무거워요.").emotion_fusion.mixed)

    def test_negation_and_scope(self):
        for sentence in ("행복한 건 아니에요.", "전혀 슬프지 않아요.", "슬프지는 않아요."):
            data = analyze_text(sentence)
            self.assertIn("negated", data.emotion_context[0].flags)
            self.assertEqual(data.emotion_fusion.candidates, [])
        data = analyze_text("불안하지 않은 것은 아니에요.")
        self.assertIn("review_negation", data.emotion_context[0].flags)
        self.assertFalse(data.emotion_fusion.candidates)
        self.assertEqual(analyze_text("안 슬퍼요. 정말 행복해요.").emotion_fusion.candidates, ["기쁨"])

    def test_subject_time_and_uncertainty(self):
        data = analyze_text("친구가 슬프다고 해서 저도 속상해요.")
        self.assertEqual([c.subject for c in data.emotion_context], ["third_party", "self"])
        data = analyze_text("예전에는 우울했는데 지금은 괜찮아요.")
        self.assertEqual([c.time for c in data.emotion_context], ["past", "current"])
        self.assertEqual(data.emotion_fusion.candidates, ["평온"])
        for s in ("친구가 많이 슬퍼해요.", "조금 외로운 것 같아요.", "내가 불안한 건지 모르겠어요."):
            self.assertFalse(analyze_text(s).emotion_fusion.candidates)

    def test_mixed_and_modifier_deduplication(self):
        data = analyze_text("기쁘지만 조금 불안해요.")
        self.assertEqual(data.emotion_context[1].cues["soft"], ["조금"])
        self.assertIn("contrast", data.emotion_context[0].flags)
        self.assertTrue(data.emotion_fusion.mixed)
        self.assertCountEqual(data.emotion_fusion.candidates, ["기쁨", "불안"])
        self.assertEqual(analyze_text("걱정이 돼요.").emotion_lexicon[0].term, "걱정되다")

    def test_no_match_and_unchanged_model(self):
        for s in ("오늘 점심으로 김밥을 먹었어요.", "전혀 슬프지 않아요.", "안녕하세요."):
            data = analyze_text(s)
            self.assertEqual(data.emotion_classification, classify_emotion(data.morphology))
            self.assertFalse(data.emotion_fusion.candidates)
        self.assertEqual(analyze_text("안녕하세요.").emotion_lexicon, [])

    @patch("backend.nlp.classification.load_emotion_model", return_value=None)
    def test_without_model(self, _):
        data = analyze_text("오늘 정말 행복해요.")
        self.assertEqual(data.emotion_fusion.comparison, "model_unavailable")
        self.assertEqual(data.emotion_fusion.candidates, ["기쁨"])
        self.assertEqual(data.emotion_context[0].cues["boost"], ["정말"])

    def test_missing_and_malformed_dictionary(self):
        self.addCleanup(lex._load.cache_clear)
        with TemporaryDirectory() as tmp, patch.object(lex, "ROOT", Path(tmp)):
            for content in (None, "{", "{}"):
                if content:
                    (Path(tmp) / "lexicon.json").write_text(content, encoding="utf8")
                lex._load.cache_clear()
                with self.assertLogs(lex.__name__, level="WARNING"):
                    data = analyze_text("오늘 슬퍼요.")
                self.assertIsNone(data.emotion_lexicon)
                self.assertIsNone(data.modules["emotion_lexicon"])
                self.assertEqual(data.emotion_fusion.comparison, "lexicon_unavailable")
                self.assertTrue(data.morphology)

    def test_missing_rules(self):
        with patch("backend.nlp.emotion_context.rules", return_value=None):
            data = analyze_text("정말 행복해요.")
            self.assertTrue(data.emotion_lexicon)
            self.assertIsNone(data.emotion_context)
            self.assertEqual(data.emotion_fusion.comparison, "context_unavailable")
            self.assertFalse(data.emotion_fusion.candidates)
        self.assertEqual(len(rules()), 11)
