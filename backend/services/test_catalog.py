from pathlib import Path

from backend.config import TESTS_DIR
from backend.schemas.psychology_test import SituationTest


def load_tests(directory: Path = TESTS_DIR) -> dict[str, SituationTest]:
    """파일명과 무관하게 JSON 내부의 고유 ID로 테스트를 찾는다."""
    catalog = {}
    for path in sorted(directory.glob("*.json")):
        try:
            item = SituationTest.model_validate_json(path.read_bytes())
        except ValueError as error:
            raise ValueError(f"{path.name} 형식 오류: {error}") from error
        if item.id in catalog:
            raise ValueError(f"{path.name} 중복 테스트 ID: {item.id}")
        catalog[item.id] = item
    return catalog
