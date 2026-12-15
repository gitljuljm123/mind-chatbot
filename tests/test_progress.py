from pathlib import Path
import itertools
import unittest
from concurrent.futures import ThreadPoolExecutor

from backend.schemas.test_answer import Answer, Submission
from backend.services.test_catalog import load_tests as load_catalog
from backend.services.test_progress import submit_answer


class ProgressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog(Path(__file__).parent / "fixtures/sample_tests")

    def play(self, name, *values):
        item = self.catalog[name]
        previous = []
        for i, value in enumerate(values):
            args = {"text": value} if isinstance(value, str) else {"numbers": value}
            answer = Answer(question_id=item.questions[i].id, **args)
            step = submit_answer(item, Submission(previous=previous, answer=answer))
            self.assertEqual(step.result is None, i + 1 != len(item.questions))
            previous.append(step.answer)
        return step

    def test_single_button_number_alias_and_sentence(self):
        for value in ([1], "1", "1번", "산책", "저는 산책을 선택할게요", "걷기"):
            with self.subTest(value=value):
                step = self.play("free_hour", value)
                self.assertEqual(step.answer.numbers, [1])
                self.assertEqual(step.result.sections[0].title, "산책으로 채우는 시간")
                self.assertIn("landscape", step.result.related_ids)

    def test_invalid_or_uncertain(self):
        for value in ([1, 2], [4], "0", "11번", "모르겠어요", "휴식 말고 산책", "산책 아니면 휴식",
                      "산책은 싫어요", "1번 2번", "2번 산책", "산책?"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.play("free_hour", value)

    def test_ambiguous_alias(self):
        item = self.catalog["free_hour"].model_copy(deep=True)
        item.questions[0].choices[1].aliases.append("산책")
        with self.assertRaisesRegex(ValueError, "다시"):
            submit_answer(item, Submission(answer=Answer(question_id="activity", text="산책")))

    def test_landscape(self):
        outcome = self.play("landscape", "바다").result
        self.assertEqual(outcome.summary, ["푸른 바다"])
        self.assertEqual(outcome.sections[0].image, "sea.svg")

    def test_every_score_combination_and_boundaries(self):
        test = self.catalog["rest_habits"]
        scores = set()
        for a, b, c in itertools.product(range(3), range(2), range(4)):
            result = self.play("rest_habits", [a + 1], [b + 1], [c + 1]).result
            expected = a + b + c
            key = "start" if expected < 2 else "pause" if expected < 5 else "regular"
            self.assertEqual(result.score, expected)
            self.assertEqual(result.sections, [test.results[key]])
            scores.add(expected)
        self.assertEqual(scores, set(range(7)))

    def test_edit_replaces_old_answer(self):
        self.play("rest_habits", [3], [2])
        revised = self.play("rest_habits", "1번", [2], "매일")
        self.assertEqual(revised.result.score, 4)
        self.assertEqual(len(revised.result.summary), 3)

    def test_emotion_cards(self):
        for value in ("기쁨, 걱정", "1번과 5번", "1 5", [1, 5]):
            step = self.play("today_cards", value)
            self.assertEqual(step.display, "기쁨, 걱정")
            self.assertEqual(len(step.result.sections), 2)
        self.assertEqual(len(self.play("today_cards", "평온").result.sections), 1)
        for value in ([1, 1], [7], [1, 2, 3, 4], "기쁨, 모름", "1, 1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.play("today_cards", value)

    def test_free_text_is_not_interpreted(self):
        answers = ["작은 집", "<b>빛</b>", "걸어가요"]
        first = self.play("woodland_house", *answers).result
        second = self.play("woodland_house", "1", "2번", "선택").result
        self.assertEqual(first.summary, answers)
        self.assertEqual(first.sections, second.sections)
        self.assertIsNone(first.score)
        with self.assertRaises(ValueError):
            self.play("woodland_house", [1])

    def test_duplicate_or_skipped_question(self):
        test = self.catalog["rest_habits"]
        first = Answer(question_id="break", numbers=[1])
        second = Answer(question_id="space", numbers=[1])
        last = Answer(question_id="finish", numbers=[1])
        for previous, answer in (([], second), ([first], first), ([first], last),
                                 ([first, first], last), ([first, second, last], last)):
            with self.assertRaises(ValueError):
                submit_answer(test, Submission(previous=previous, answer=answer))

    def test_concurrent_answers_are_independent(self):
        def complete(index):
            return self.play("woodland_house", str(index), "창문", "문").result.summary[0]

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(complete, range(20))), list(map(str, range(20))))

    def test_choice_may_start_with_conversation_prefix(self):
        item = self.catalog["free_hour"].model_copy(deep=True)
        item.questions[0].choices[0].text = "오늘은 조금 걸을래요."
        answer = Answer(question_id="activity", text="오늘은 조금 걸을래요.")
        step = submit_answer(item, Submission(answer=answer))
        self.assertEqual(step.answer.numbers, [1])
