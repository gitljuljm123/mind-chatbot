from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from backend.config import MESSAGE_LIMIT
from backend.schemas.language import LanguageAnalysis


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    user: str = Field(min_length=1, max_length=400)
    assistant: str = Field(min_length=1, max_length=400)


class ChatRequest(BaseModel):
    session: str | None = Field(default=None, pattern=r"^[a-f0-9]{48}$")
    context: list[Turn] = Field(default_factory=list, max_length=3)
    model_config = ConfigDict(extra="forbid")

    message: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=MESSAGE_LIMIT),
    ]


class ChatUsage(BaseModel):
    requests: int
    tokens: int
    estimated_usd: Decimal


class ChatResponse(BaseModel):
    reply: str
    mode: Literal["development", "openai", "safety", "fallback"] = "development"
    usage: ChatUsage | None = Field(default=None, exclude_if=lambda value: value is None)


class AnalyzedChatResponse(ChatResponse):
    analysis: LanguageAnalysis | None
    analysis_unavailable: bool = Field(default=False, exclude_if=lambda value: not value)
