from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Token:
    form: str
    pos: str


class MorphologicalAnalyzer(Protocol):
    def tokenize(self, text: str) -> list[Token]:
        """표면형과 품사 태그를 반환한다."""
        ...
