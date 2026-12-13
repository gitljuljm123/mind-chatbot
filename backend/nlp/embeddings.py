from collections.abc import Sequence
from typing import Protocol


class SentenceEncoder(Protocol):
    def encode(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        """추천과 검색에 사용할 벡터를 입력 문장 순서로 반환한다."""
        ...
