import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.services import test_catalog


class TestCatalog(unittest.TestCase):
    def test_example(self):
        catalog = test_catalog.load_tests()
        self.assertTrue(catalog)
        for item in catalog.values():
            for choice in item.choices:
                self.assertIn(choice.result_id, item.results)

    def test_missing_result(self):
        example = next(iter(test_catalog.load_tests().values())).model_dump()
        example["choices"][0]["result_id"] = "missing"
        with TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            path.write_text(json.dumps(example), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "broken.json"):
                test_catalog.load_tests(Path(folder))

    def test_duplicate_id(self):
        example = next(iter(test_catalog.load_tests().values())).model_dump_json()
        with TemporaryDirectory() as folder:
            for name in ("first.json", "second.json"):
                (Path(folder) / name).write_text(example, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "중복 테스트 ID"):
                test_catalog.load_tests(Path(folder))
