"""data/tests의 버전 2 콘텐츠. 문항 순서가 곧 진행 순서다."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Category = Literal["성격", "인간관계", "감정", "가치관", "연애", "자아 탐색", "상상·재미"]
TestType = Literal["single_choice", "image_choice", "score", "emotion_card", "free_text"]
Identifier = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_-]{0,63}$")]
# frontend/assets/images/ 아래의 상대 경로만 허용한다.
ImagePath = Annotated[str, StringConstraints(
    pattern=r"^(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(?:svg|webp|png|jpg|jpeg|avif)$"
)]


class ContentModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, str_strip_whitespace=True, str_min_length=1
    )


class Choice(ContentModel):
    text: str
    aliases: list[str] = Field(default_factory=list)
    description: str | None = None
    image: ImagePath | None = None
    result_id: Identifier | None = None
    score: int | None = None


class Question(ContentModel):
    id: Identifier
    text: str
    choices: list[Choice] = Field(default_factory=list)
    min_select: int = Field(default=1, ge=1)
    max_select: int = Field(default=1, ge=1)


class Result(ContentModel):
    title: str
    description: str
    keywords: list[str] = Field(default_factory=list)
    image: ImagePath | None = None
    follow_up: str | None = None
    related_ids: list[Identifier] = Field(default_factory=list)


class ScoreRange(ContentModel):
    min: int
    max: int
    result_id: Identifier


class PsychologyTest(ContentModel):
    schema_version: Literal[2]
    id: Identifier
    title: str
    intro: str
    category: Category
    type: TestType
    nature: Literal["오락형", "심리학 기반"]
    minutes: int = Field(gt=0)
    image: ImagePath | None = None
    keywords: list[str] = Field(default_factory=list)
    emotions: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    search_description: str | None = None
    questions: list[Question] = Field(min_length=1)
    ranges: list[ScoreRange] = Field(default_factory=list)
    results: dict[Identifier, Result] = Field(min_length=1)
    follow_up: str | None = None
    related_ids: list[Identifier] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    usage: str | None = None
    notice: str | None = None

    @model_validator(mode="after")
    def check_content(self) -> Self:
        if len({q.id for q in self.questions}) != len(self.questions):
            raise ValueError("문항 ID가 중복됩니다.")
        if self.type not in ("score", "free_text") and len(self.questions) != 1:
            raise ValueError("이 유형에는 문항을 하나만 넣어 주세요.")
        if self.type != "score" and self.ranges:
            raise ValueError("점수형에만 ranges를 사용할 수 있습니다.")

        mapped = set()
        for q in self.questions:
            if self.type != "emotion_card" and (q.min_select, q.max_select) != (1, 1):
                raise ValueError("감정 카드에서만 선택 개수를 변경할 수 있습니다.")
            if self.type == "free_text":
                if q.choices:
                    raise ValueError("자유 응답형에는 선택지가 없습니다.")
                continue
            if len(q.choices) < 2 or not q.min_select <= q.max_select <= len(q.choices):
                raise ValueError(f"{q.id} 선택지 수 또는 선택 범위를 확인하세요.")
            if len({c.text.casefold() for c in q.choices}) != len(q.choices):
                raise ValueError(f"{q.id} 선택지 문구가 중복됩니다.")
            for choice in q.choices:
                if self.type == "score":
                    if choice.score is None or choice.result_id is not None:
                        raise ValueError(f"{q.id} 점수형 선택지에는 score만 지정하세요.")
                elif choice.result_id is None or choice.score is not None:
                    raise ValueError(f"{q.id} 선택지에는 점수 대신 result_id가 필요합니다.")
                else:
                    mapped.add(choice.result_id)

        if self.type == "score":
            self.check_ranges()
            mapped = {r.result_id for r in self.ranges}
        if self.type == "free_text":
            if len(self.results) != 1:
                raise ValueError("자유 응답형은 공통 마무리 결과 한 개가 필요합니다.")
        elif mapped != self.results.keys():
            raise ValueError("참조하는 결과 ID와 results의 키가 일치해야 합니다.")
        return self

    def check_ranges(self) -> None:
        low = sum(min(c.score for c in q.choices) for q in self.questions)
        high = sum(max(c.score for c in q.choices) for q in self.questions)
        start = low
        for band in self.ranges:
            if band.min != start or band.min > band.max:
                raise ValueError(f"점수 구간은 {start}점부터 빈틈과 겹침 없이 작성하세요.")
            start = band.max + 1
        if start != high + 1:
            raise ValueError(f"점수 구간은 {low}~{high}점 전체를 포함해야 합니다.")
