"""첫 콘텐츠 형식은 한 문항에서 선택지 하나를 고르는 상황형이다."""

from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ContentModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)


class Choice(ContentModel):
    text: str
    result_id: str


class Result(ContentModel):
    title: str
    description: str


class SituationTest(ContentModel):
    schema_version: Literal[1]
    id: str
    type: Literal["situation"]
    title: str
    question: str
    choices: list[Choice] = Field(min_length=2)
    results: dict[str, Result]

    @model_validator(mode="after")
    def validate_result_ids(self) -> Self:
        if {choice.result_id for choice in self.choices} != set(self.results):
            raise ValueError("선택지가 참조하는 결과 ID와 results의 키가 일치해야 합니다.")
        return self
