from dataclasses import dataclass
from typing import Literal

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


class EmotionScore(BaseModel):
    id: int
    label: str
    group: str
    score: float = Field(allow_inf_nan=False)


class EmotionClassification(BaseModel):
    model: str
    method: str
    labels: list[str]
    groups: list[str]
    scores: list[EmotionScore]
    abstained: bool
    abstention_reason: Literal["no_features", "no_positive_scores"] | None
    no_emotion: bool


class LexiconHit(BaseModel):
    id: str
    text: str
    term: str
    kind: Literal["noun", "predicate", "phrase"]
    labels: list[str]
    emotions: list[str]
    start: int
    length: int
    token_indices: list[int]
    context_required: bool
    internal_operator: bool = False
    evidence: str


class EmotionContext(BaseModel):
    start: int
    flags: list[str]
    cues: dict[str, list[str]]
    time: Literal["past", "current", "unknown"]
    subject: Literal["third_party", "self", "unknown"]


class EmotionFusion(BaseModel):
    comparison: str
    candidates: list[str]
    matched: list[str]
    mixed: bool
    reasons: list[str]
    summary: str


class TopicScore(BaseModel):
    name: str
    cosine: float


class TopicAnalysis(BaseModel):
    primary: str | None
    scores: dict[str, float]
    top3: list[TopicScore]
    hold_reason: str | None


class Recommendation(BaseModel):
    declined: bool = False
    test_id: str | None = None
    title: str | None = None
    reason: str | None = None
    hold_reason: str | None = None
    cosine: float | None = None
    score: float | None = None
    components: dict[str, float | None] = Field(default_factory=dict)
    weights: dict[str, float] = Field(default_factory=dict)


class Reference(BaseModel):
    id: str
    title: str
    approach: str
    cosine: float = Field(ge=-1, le=1)
    source_title: str
    author: str
    url: str


class Retrieval(BaseModel):
    status: Literal["matched", "skipped", "no_match", "unavailable"]
    reason: str | None = None
    matches: list[Reference] = Field(default_factory=list)


class LanguageAnalysis(BaseModel):
    rag_retrieval: Retrieval | None = None
    topic_classification: TopicAnalysis | None = None
    test_recommendation: Recommendation | None = None
    text: str
    sentences: list[Sentence]
    morphology: list[Token]
    keywords: list[str]
    linguistic_expressions: list[Expression]
    emotion_classification: EmotionClassification | None = None
    emotion_lexicon: list[LexiconHit] | None = None
    emotion_context: list[EmotionContext] | None = None
    emotion_fusion: EmotionFusion
    modules: dict[str, str | None]
