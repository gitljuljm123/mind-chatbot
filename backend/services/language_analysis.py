"""분석 결과는 응답 하나에서만 사용한다. 원문 또는 사용자별 결과를 서버에 캐시하지 않는다."""

import re

from backend.nlp.classification import classify_emotion
from backend.nlp.expressions import detect_expressions
from backend.nlp.keywords import extract_keywords
from backend.nlp.morphology import analyzer
from backend.schemas.language import LanguageAnalysis


def analyze_text(text: str) -> LanguageAnalysis:
    sentences, tokens = analyzer.analyze(text)
    emotion = classify_emotion(tokens)
    return LanguageAnalysis(
        text=text,
        sentences=sentences,
        morphology=tokens,
        keywords=extract_keywords(tokens),
        linguistic_expressions=detect_expressions(text, sentences, tokens),
        emotion_classification=emotion,
        modules={
            "morphology": "kiwi", "keywords": "rules", "linguistic_expressions": "rules",
            "emotion_lexicon": None, "emotion_classification": emotion.model if emotion else None,
            "topic_classification": None,
            "embeddings": None, "test_recommendation": None, "rag_retrieval": None,
        },
    )


def analyze_message(text: str) -> LanguageAnalysis | None:
    """채팅이나 자유 응답에서 번호만 전송한 경우 이전 문장 분석을 유지한다."""
    if re.fullmatch(r"\d+\s*번?(?:[\s,、/+]+[0-9]+\s*번?)*[.!]?", text):
        return None
    return analyze_text(text)
