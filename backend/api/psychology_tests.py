from functools import lru_cache
from typing import get_args

from fastapi import APIRouter, HTTPException, Response

from backend.schemas.psychology_test import Category
from backend.schemas.test_answer import AnalyzedStep, Step, Submission
from backend.services.language_analysis import analyze_message
from backend.services.test_catalog import load_tests
from backend.services.test_progress import submit_answer

router = APIRouter(prefix="/tests")


@lru_cache(maxsize=1)
def _catalog():
    # 캐시에는 검증된 콘텐츠만 둔다. 오류가 있어도 일반 채팅은 사용할 수 있다.
    try:
        return load_tests()
    except ValueError:
        raise HTTPException(503, "테스트 자료를 읽지 못했어요. JSON 파일을 확인해 주세요.") from None


@router.get("")
def list_tests() -> dict:
    public = {
        "id": True, "type": True, "title": True, "intro": True, "category": True,
        "minutes": True, "nature": True, "image": True, "notice": True, "usage": True,
        "sources": True,
        "questions": {"__all__": {
            "id": True, "text": True, "min_select": True, "max_select": True,
            "choices": {"__all__": {"text", "image", "description"}},
        }},
    }
    return {
        "categories": get_args(Category),
        "tests": [t.model_dump(include=public, exclude_none=True) for t in _catalog().values()],
    }


@router.post("/{test_id}/answer")
def answer_test(test_id: str, submission: Submission, response: Response,
                analyze: bool = False) -> AnalyzedStep | Step:
    response.headers["Cache-Control"] = "no-store"
    test = _catalog().get(test_id)
    if test is None:
        raise HTTPException(404, "해당 테스트를 찾지 못했어요.")
    try:
        step = submit_answer(test, submission)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    if analyze and test.type == "free_text":
        return AnalyzedStep(**step.model_dump(), analysis=analyze_message(step.answer.text, during_test=True))
    return step
