import json
from pathlib import Path

from backend.config import TESTS_DIR
from backend.schemas.psychology_test import PsychologyTest


def _unique_keys(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"중복 JSON 키: {key}")
        record[key] = value
    return record


def load_tests(directory: Path = TESTS_DIR) -> dict[str, PsychologyTest]:
    """모든 파일을 검증한 뒤 파일 순서에 상관없이 관련 테스트를 연결한다."""
    catalog = {}
    filenames = {}
    for path in sorted(directory.glob("*.json")):
        try:
            raw = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_keys)
            item = PsychologyTest.model_validate(raw)
        except (OSError, ValueError) as error:
            raise ValueError(f"{path.name} 형식 오류: {error}") from error
        if item.id in catalog:
            raise ValueError(f"{path.name} 중복 테스트 ID: {item.id}")
        catalog[item.id] = item
        filenames[item.id] = path.name

    for item in catalog.values():
        for section in (item, *item.results.values()):
            for target in section.related_ids:
                if target == item.id or target not in catalog:
                    raise ValueError(f"{filenames[item.id]} 잘못된 관련 테스트 ID: {target}")
    return catalog
