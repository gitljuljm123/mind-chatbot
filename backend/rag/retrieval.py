from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Passage:
    text: str
    source: str


class Retriever(Protocol):
    async def search(self, query: str, *, limit: int = 3) -> Sequence[Passage]:
        """심리학 자료나 대화 예시를 출처와 함께 관련도 순으로 반환한다."""
        ...


class GroundedGenerator(Protocol):
    async def generate(self, message: str, passages: Sequence[Passage]) -> str:
        """사용자의 발화와 검색한 자료를 바탕으로 답변을 생성한다."""
        ...
