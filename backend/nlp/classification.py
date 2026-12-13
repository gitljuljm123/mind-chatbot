from collections.abc import Sequence
from typing import Protocol

from backend.nlp.morphology import Token


class EmotionLexicon(Protocol):
    def score(self, tokens: Sequence[Token]) -> dict[str, float]:
        """사전에 따른 감정별 점수를 반환한다."""
        ...


class TextClassifier(Protocol):
    def predict(self, text: str) -> str:
        """감정과 주제에 각각 따로 학습한 분류기를 연결한다."""
        ...
