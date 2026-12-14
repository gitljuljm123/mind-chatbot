"""브라우저가 보낼 수 있는 답변은 문항 ID와 번호 목록 또는 문장뿐이다."""

from typing import Annotated, Self

from pydantic import Field, StringConstraints, model_validator

from backend.config import MESSAGE_LIMIT
from backend.schemas.language import LanguageAnalysis
from backend.schemas.psychology_test import ContentModel, Identifier, Result


class Answer(ContentModel):
    question_id: Identifier
    numbers: list[Annotated[int, Field(ge=1)]] | None = Field(default=None, min_length=1)
    text: Annotated[str, StringConstraints(max_length=MESSAGE_LIMIT)] | None = None

    @model_validator(mode="after")
    def check_value(self) -> Self:
        if (self.numbers is None) == (self.text is None):
            raise ValueError("번호 목록 또는 문장 중 하나만 입력하세요.")
        return self


class Submission(ContentModel):
    previous: list[Answer] = Field(default_factory=list)
    answer: Answer


class Outcome(ContentModel):
    sections: list[Result]
    score: int | None
    summary: list[str]
    follow_up: str | None
    related_ids: list[Identifier]


class Step(ContentModel):
    answer: Answer
    display: str
    result: Outcome | None


class AnalyzedStep(Step):
    analysis: LanguageAnalysis | None
