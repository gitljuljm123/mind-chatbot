from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

from backend.config import MESSAGE_LIMIT


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=MESSAGE_LIMIT),
    ]


class ChatResponse(BaseModel):
    reply: str
    mode: Literal["development"] = "development"
