from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.config import MESSAGE_LIMIT
from backend.nlp.morphology import Sentence, Token


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    text: str = Field(min_length=1, max_length=MESSAGE_LIMIT)

    @field_validator("text")
    @classmethod
    def check_text(cls, text: str) -> str:
        if not text.strip():
            raise ValueError("분석할 문장이 필요합니다.")
        # 독립 분석 API에서는 앞뒤 공백을 포함한 원문의 위치를 유지한다.
        return text


@dataclass(frozen=True, slots=True)
class Expression:
    type: str
    text: str
    normalized: str
    start: int
    length: int
    token_indices: list[int]
    target: str | None


class LanguageAnalysis(BaseModel):
    text: str
    sentences: list[Sentence]
    morphology: list[Token]
    keywords: list[str]
    linguistic_expressions: list[Expression]
    modules: dict[str, str | None]
