"""로컬에서 학습한 KOTE 모델만 한 번 읽고 현재 요청의 토큰으로 예측한다."""

import hashlib
import json
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from io import BytesIO
from threading import Lock
from typing import Any, Protocol

from backend.config import MODEL_PATH, MODEL_RECEIPT
from backend.nlp.emotion_features import (
    PREPROCESSING, emotion_features, group_mapping, label_names, runtime_versions,
)
from backend.nlp.morphology import Token
from backend.schemas.language import EmotionClassification, EmotionScore

_lock = Lock()
_log = logging.getLogger(__name__)


class EmotionLexicon(Protocol):
    def score(self, tokens: Sequence[Token]) -> dict[str, float]:
        """사전에 따른 감정별 점수를 반환한다."""
        ...


class TextClassifier(Protocol):
    def predict(self, text: str) -> str:
        """향후 주제 분류기 인터페이스."""
        ...


@dataclass(frozen=True)
class EmotionModel:
    name: str
    vectorizer: Any
    classifier: Any
    labels: list[str]
    groups: dict[str, str]

    def interpret(self, margins: Sequence[float], *, has_features: bool = True) -> EmotionClassification:
        scores = [
            EmotionScore(id=i, label=label, group=self.groups[label], score=float(value))
            for i, (label, value) in enumerate(zip(self.labels, margins, strict=True))
        ]
        scores.sort(key=lambda row: row.score, reverse=True)
        # 영벡터일 때는 절편만 남는다. 원점수는 보존하고 문장 예측은 보류한다.
        active = [row for row in scores if row.score > 0] if has_features else []
        reason = None
        if not active:
            reason = "no_positive_scores" if has_features else "no_features"
        return EmotionClassification(
            model=self.name, method="Kiwi + TF-IDF + SVM (LinearSVC)",
            labels=[row.label for row in active],
            groups=list(dict.fromkeys(row.group for row in active)),
            scores=scores, abstained=not active, abstention_reason=reason,
            no_emotion=any(row.id == 24 for row in active),
        )

    def predict(self, tokens: Sequence[Token]) -> EmotionClassification:
        x = self.vectorizer.transform([emotion_features(tokens)])
        return self.interpret(self.classifier.decision_function(x)[0], has_features=x.nnz > 0)


def _read_local_model() -> EmotionModel:
    # joblib 역직렬화 전에 학습 시 별도로 기록한 해시와 실행 환경을 대조한다.
    receipt = json.loads(MODEL_RECEIPT.read_text(encoding="utf-8"))
    payload = MODEL_PATH.read_bytes()
    if hashlib.sha256(payload).hexdigest() != receipt["sha256"] or receipt["versions"] != runtime_versions():
        raise ValueError("모델 파일 또는 실행 환경 불일치")

    import joblib

    bundle = joblib.load(BytesIO(payload))
    meta = bundle["metadata"]
    names = label_names()
    ids = list(range(len(names)))
    vectorizer, classifier = bundle["vectorizer"], bundle["classifier"]
    if (meta["preprocessing"] != PREPROCESSING or meta["versions"] != receipt["versions"]
            or meta["labels"] != names or list(bundle["encoder"].classes_) != ids
            or list(classifier.classes_) != ids or len(classifier.estimators_) != len(names)
            or len(vectorizer.vocabulary_) != classifier.n_features_in_):
        raise ValueError("모델과 전처리 혹은 레이블 설정 불일치")
    return EmotionModel(meta["model"], vectorizer, classifier, names, group_mapping(names))


@cache
def load_emotion_model() -> EmotionModel | None:
    if not MODEL_PATH.is_file():
        return None
    try:
        return _read_local_model()
    except Exception as exc:
        # 선택 모듈의 손상, 버전 충돌 등으로 채팅을 중단하지 않는다.
        _log.warning("감정 모델 미연결 (%s). 로컬 학습 파일과 설정을 확인하세요.", type(exc).__name__)
        return None


def classify_emotion(tokens: Sequence[Token]) -> EmotionClassification | None:
    with _lock:
        model = load_emotion_model()
    if model is None:
        return None
    try:
        return model.predict(tokens)
    except Exception as exc:
        _log.warning("감정 추론 실패 (%s)", type(exc).__name__)
        return None
