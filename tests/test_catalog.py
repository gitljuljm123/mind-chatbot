import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.services import test_catalog


SAMPLES = Path(__file__).parent / "fixtures/sample_tests"


class TestCatalog(unittest.TestCase):
    def test_example(self):
        catalog = test_catalog.load_tests(SAMPLES)
        self.assertTrue(catalog)
        for item in catalog.values():
            for question in item.questions:
                for choice in question.choices:
                    if item.type == "score":
                        self.assertIsInstance(choice.score, int)
                    else:
                        self.assertIn(choice.result_id, item.results)
            for band in item.ranges:
                self.assertIn(band.result_id, item.results)

    def test_missing_result(self):
        example = test_catalog.load_tests(SAMPLES)["free_hour"].model_dump()
        example["questions"][0]["choices"][0]["result_id"] = "missing"
        with TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            path.write_text(json.dumps(example), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "broken.json"):
                test_catalog.load_tests(Path(folder))

    def test_duplicate_id(self):
        example = next(iter(test_catalog.load_tests(SAMPLES).values())).model_dump_json()
        with TemporaryDirectory() as folder:
            for name in ("first.json", "second.json"):
                (Path(folder) / name).write_text(example, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "중복 테스트 ID"):
                test_catalog.load_tests(Path(folder))

    def assert_broken(self, data, pattern):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            text = data if isinstance(data, str) else json.dumps(data)
            path.write_text(text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, pattern):
                test_catalog.load_tests(path.parent)

    def test_duplicate_json_keys_and_bad_syntax(self):
        self.assert_broken('{"id":"example","id":"other"}', "중복 JSON 키")
        self.assert_broken('{"id":', "invalid.json")

    def test_invalid_score_ranges(self):
        for index, bound, value in ((0, "min", -1), (1, "min", 3), (1, "min", 1),
                                    (1, "max", 1), (2, "max", 5), (2, "max", 7)):
            data = test_catalog.load_tests(SAMPLES)["rest_habits"].model_dump()
            data["ranges"][index][bound] = value
            with self.subTest(index=index, bound=bound, value=value):
                self.assert_broken(data, "점수 구간")

    def test_schema_and_related_tests(self):
        item = test_catalog.load_tests(SAMPLES)["today_cards"]
        for field, value in (("schema_version", 1), ("type", "ranking"), ("category", "기타"),
                             ("unknown", 10), ("image", "https://example.com/a.jpg"),
                             ("image", "../a.jpg"), ("title", "  ")):
            with self.subTest(field=field):
                self.assert_broken({**item.model_dump(), field: value}, "형식 오류")
        for target in ("unknown", item.id):
            self.assert_broken({**item.model_dump(), "related_ids": [target]}, "관련 테스트 ID")

    def test_invalid_selection_limits(self):
        for low, high in ((0, 1), (2, 1), (1, 7)):
            data = test_catalog.load_tests(SAMPLES)["today_cards"].model_dump()
            data["questions"][0].update(min_select=low, max_select=high)
            self.assert_broken(data, "형식 오류")

    def test_inconsistent_question_data(self):
        catalog = test_catalog.load_tests(SAMPLES)
        for test_id, change in (("rest_habits", {"score": None}), ("rest_habits", {"score": True}),
                                ("landscape", {"score": 3}), ("free_hour", {"result_id": None})):
            data = catalog[test_id].model_dump()
            data["questions"][0]["choices"][0].update(change)
            self.assert_broken(data, "형식 오류")
        data = catalog["woodland_house"].model_dump()
        data["questions"][1]["id"] = data["questions"][0]["id"]
        self.assert_broken(data, "문항 ID")
        data = catalog["today_cards"].model_dump()
        data["results"]["unused"] = data["results"]["joy"]
        self.assert_broken(data, "결과 ID")

    def test_documented_example_can_be_added_by_json_alone(self):
        from backend.config import ROOT_DIR
        from backend.schemas.test_answer import Answer, Submission
        from backend.services.test_progress import submit_answer

        guide = (ROOT_DIR / "docs" / "test-json.md").read_text(encoding="utf-8")
        example = guide.split("```json\n", 1)[1].split("```", 1)[0]
        with TemporaryDirectory() as folder:
            directory = Path(folder)
            for file in SAMPLES.glob("*.json"):
                (directory / file.name).write_bytes(file.read_bytes())
            (directory / "quiet_time.json").write_text(example, encoding="utf-8")
            item = test_catalog.load_tests(directory)["quiet_time"]
            answer = Answer(question_id="activity", text="저는 책 읽기를 선택할게요")
            result = submit_answer(item, Submission(answer=answer)).result
            self.assertEqual(result.sections[0].title, "책 속으로 떠나는 오후")
