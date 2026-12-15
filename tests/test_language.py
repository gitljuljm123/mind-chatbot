"""Kiwi를 실제 실행해 원문 위치, 표현, 핵심 단어와 선택 인식을 검증한다."""

import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from backend.nlp.choice_matching import recognize_choices
from backend.nlp.morphology import analyzer, pos_name
from backend.schemas.psychology_test import Choice, Question
from backend.services.language_analysis import analyze_message, analyze_text
from backend.services.test_catalog import load_tests as load_catalog


class AnalysisTests(unittest.TestCase):
    def test_single_pass_and_original_offsets(self):
        text = "  오늘 정말 행복해요.\n어제 많이 걸었어요.  "
        with patch.object(analyzer, "analyze", wraps=analyzer.analyze) as run:
            data = analyze_text(text)
            run.assert_called_once_with(text)
        self.assertEqual(data.text, text)
        self.assertEqual([s.text for s in data.sentences], ["오늘 정말 행복해요.", "어제 많이 걸었어요."])
        for s in data.sentences:
            self.assertEqual(text[s.start:s.start+s.length], s.text)
            tokens = data.morphology[s.token_start:s.token_start+s.token_count]
            self.assertTrue(tokens)
            self.assertTrue(all(s.start <= t.start <= t.end <= s.start+s.length for t in tokens))
        self.assertIn("행복하다", data.keywords)
        self.assertIn("걷다", data.keywords)
        walk = next(t for t in data.morphology if t.form == "걷")
        self.assertEqual(walk.pos, "VV-I")
        self.assertIn("동사", walk.pos_name)
        self.assertIsNone(pos_name("NOT_REGISTERED"))

    @patch("backend.nlp.classification.load_emotion_model", return_value=None)
    @patch("backend.services.recommendations.get_encoder", return_value=None)
    def test_job_preparation(self, _encoder, _missing):
        text = "요즘 취업 준비가 너무 힘들어요."
        data = analyze_text(text)
        self.assertEqual(data.keywords, ["요즘", "취업", "준비", "너무", "힘들다"])
        self.assertIn(("가", "JKS", "주격 조사"),
                      [(t.form, t.pos, t.pos_name) for t in data.morphology])
        self.assertEqual([(e.type, e.text, e.target) for e in data.linguistic_expressions],
                         [("time", "요즘", None), ("intensifier", "너무", "힘들다")])
        self.assertEqual(data.modules["morphology"], "kiwi")
        self.assertEqual(data.modules["emotion_lexicon"], "maeum_v1")
        for name in ("emotion_classification", "topic_classification",
                     "embeddings", "test_recommendation", "rag_retrieval"):
            self.assertIsNone(data.modules[name])

    def test_negation_and_longest_pattern(self):
        for text, normalized, target in (
            ("전혀 슬프지 않아요.", "지 않다", "슬프다"),
            ("친구를 만나고 싶지 않아요.", "고 싶지 않다", "만나다"),
            ("공부를 못해서 속상해요.", "못", "하다"),
            ("안 나가요.", "안", "나가다"),
            ("그건 아니에요.", "아니다", None),
            ("시간이 없어요.", "없다", None),
            ("가지 못했어요.", "지 못하다", "가다"),
        ):
            with self.subTest(sentence=text):
                data = analyze_text(text)
                hits = [e for e in data.linguistic_expressions if e.type == "negation"]
                self.assertEqual(len(hits), 1)
                hit = hits[0]
                self.assertEqual((hit.normalized, hit.target), (normalized, target))
                self.assertEqual(text[hit.start:hit.start+hit.length], hit.text)
                self.assertEqual(data.morphology[hit.token_indices[0]].start, hit.start)
                self.assertEqual(data.morphology[hit.token_indices[-1]].end, hit.start + hit.length)

    def test_no_substring_negations_or_cross_sentence_target(self):
        for text in ("안녕하세요.", "안경을 쓰고 집 안에 가요.", "안심했어요."):
            self.assertNotIn("negation", [e.type for e in analyze_text(text).linguistic_expressions])
        data = analyze_text("너무. 집에 가요.")
        self.assertTrue(all(e.target is None for e in data.linguistic_expressions))

    def test_contrast_and_mitigation(self):
        data = analyze_text("기쁘지만 조금 불안해요.")
        self.assertEqual([(e.type, e.text, e.target) for e in data.linguistic_expressions],
                         [("contrast", "지만", None), ("mitigator", "조금", "불안하다")])
        self.assertIn("기쁘다", data.keywords)
        self.assertIn("불안하다", data.keywords)
        other = analyze_text("하지만 그런데 그래도 반면, 힘들지만 공부했는데 시간이 없었어요.")
        self.assertEqual([e.text for e in other.linguistic_expressions if e.type == "contrast"],
                         ["하지만", "그런데", "그래도", "반면", "지만", "는데"])

    def test_intensity_and_time_vocabulary(self):
        for words, kind in (
            ("너무 정말 진짜 매우 엄청 굉장히 상당히", "intensifier"),
            ("조금 약간 별로", "mitigator"),
            ("요즘 최근 오늘 어제", "time"),
            ("매일 항상 자주 가끔 계속", "frequency"),
        ):
            with self.subTest(kind=kind):
                data = analyze_text(words)
                self.assertEqual([e.text for e in data.linguistic_expressions if e.type == kind],
                                 words.split())

    def test_keywords_keep_raw_tokens_and_exclude_stopwords(self):
        ordinary = analyze_text("그냥 평범한 하루였어요.")
        self.assertEqual(ordinary.keywords, ["평범하다", "하루"])
        self.assertIn("그냥", [t.form for t in ordinary.morphology])
        self.assertEqual(ordinary.linguistic_expressions, [])
        daily = analyze_text("매일 똑같은 일이 반복돼요.")
        self.assertIn("반복되다", daily.keywords)
        self.assertEqual(daily.linguistic_expressions[0].type, "frequency")
        self.assertIn("않다", analyze_text("슬프지 않아요.").keywords)

    def test_analyzer_shared_without_message_cache(self):
        texts = ["오늘 정말 행복해요.", "매일 산책해요.", "걷고 싶어요."]
        analyze_text(texts[0])
        model = analyzer._kiwi
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(analyze_text, texts))
        self.assertIs(model, analyzer._kiwi)
        self.assertEqual([d.text for d in results], texts)

    def test_numbers_skip_kiwi(self):
        with patch.object(analyzer, "analyze") as run:
            for value in ("1", "2번", "1, 3", "2번 4번"):
                self.assertIsNone(analyze_message(value))
            run.assert_not_called()


class ChoiceMorphologyTests(unittest.TestCase):
    def setUp(self):
        self.questions = (
            load_catalog(Path(__file__).parent / "fixtures/sample_tests")["free_hour"].questions[0],
            Question(id="activity", text="고르세요.", choices=[
                Choice(text=x) for x in ("산책하기", "친구 만나기", "집에서 쉬기")
            ]),
        )

    def test_intent_works_without_custom_aliases(self):
        for question in self.questions:
            for text, result in (
                ("산책", 1), ("산책할래요", 1), ("산책하고 싶어요", 1),
                ("저는 산책을 선택할게요", 1), ("친구를 만날래요", 2),
                ("집에서 쉬고 싶어요", 3), ("산책보다는 집에서 쉬고 싶어요.", 3),
            ):
                with self.subTest(text=text):
                    self.assertEqual(recognize_choices(text, question), [result])

    def test_negative_and_ambiguous_remain_unanswered(self):
        for question in self.questions:
            for text in ("산책은 싫어요", "산책하고 싶지 않아요", "친구를 만나는 건 별로예요",
                         "산책하고 싶어요?", "산책보다 집에서 쉬기", "산책 아니면 친구 만나기",
                         "산책보다는 집에서 쉬고 싶지 않아요", "다른 일보다 산책하고 싶어요"):
                with self.subTest(text=text), self.assertRaisesRegex(ValueError, "다시"):
                    recognize_choices(text, question)
