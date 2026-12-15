import unittest

from backend.config import FRONTEND_DIR
from backend.schemas.test_answer import Answer, Submission
from backend.services.test_catalog import load_tests as load_catalog
from backend.services.test_progress import submit_answer


class FinalCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tests = load_catalog()

    def play(self, key, values):
        answers = []
        for q, value in zip(self.tests[key].questions, values, strict=True):
            fields = {"text": value} if isinstance(value, str) else {"numbers": value}
            step = submit_answer(self.tests[key], Submission(
                previous=answers, answer=Answer(question_id=q.id, **fields)))
            answers.append(step.answer)
        self.assertTrue(step.result.follow_up)
        self.assertTrue(step.result.related_ids)
        self.assertTrue(set(step.result.related_ids) <= self.tests.keys())
        return step.result

    def test_catalog_and_choices(self):
        self.assertEqual(list(self.tests), [
            "extraversion_scale", "rainy_day_umbrella", "mind_emotion_cards",
            "desert_companion", "love_expression", "self_esteem_scale", "forest_house"])
        for key in ("rainy_day_umbrella", "desert_companion", "love_expression", "mind_emotion_cards"):
            for i, choice in enumerate(self.tests[key].questions[0].choices, 1):
                result = self.play(key, [[i]])
                self.assertEqual(result.sections, [self.tests[key].results[choice.result_id]])
                if key == "desert_companion":
                    self.assertEqual(result.sections[0].image, choice.image)
                    self.assertTrue((FRONTEND_DIR / "assets/images" / choice.image).is_file())
        self.assertEqual(len(self.play("mind_emotion_cards", [[1, 4, 8]]).sections), 3)
        texts = ["작은 집", "조용한 방", "창가에 앉아요"]
        self.assertEqual(self.play("forest_house", texts).summary, texts)

    def test_reverse_scores_and_every_total(self):
        for key, low, high, reverse in [
            ("extraversion_scale", 1, 5, {2, 4, 6, 8, 10}),
            ("self_esteem_scale", 0, 3, {2, 5, 6, 8, 9}),
        ]:
            test = self.tests[key]
            self.assertEqual(len(test.questions), 10)
            for i, q in enumerate(test.questions, 1):
                self.assertEqual([c.score for c in q.choices],
                                 sorted(range(low, high + 1), reverse=i in reverse))
            for total in range(low * 10, high * 10 + 1):
                extra = total - low * 10
                answers = []
                for i in range(1, 11):
                    delta = min(extra, high - low)
                    extra -= delta
                    answers.append([1 + (high - low - delta if i in reverse else delta)])
                result = self.play(key, answers)
                self.assertEqual(result.score, total)
                band = next(b for b in test.ranges if b.min <= total <= b.max)
                self.assertEqual(result.sections, [test.results[band.result_id]])
