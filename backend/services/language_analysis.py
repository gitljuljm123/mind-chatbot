"""분석 결과는 응답 하나에서만 사용한다. 원문 또는 사용자별 결과를 서버에 캐시하지 않는다."""

import re

from backend.nlp.classification import classify_emotion
from backend.nlp.emotion_context import analyze_context
from backend.nlp.emotion_fusion import fuse
from backend.nlp.emotion_lexicon import detect
from backend.nlp.expressions import detect_expressions
from backend.nlp.keywords import extract_keywords
from backend.nlp.morphology import analyzer
from backend.schemas.language import LanguageAnalysis
from backend.services.recommendations import analyze_semantics


def analyze_text(text: str, *, during_test: bool = False) -> LanguageAnalysis:
    sentences, tokens = analyzer.analyze(text)
    emotion = classify_emotion(tokens)
    expressions = detect_expressions(text, sentences, tokens)
    hits = detect(text, sentences, tokens)
    contexts = analyze_context(text, sentences, tokens, expressions, hits)
    fusion = fuse(emotion, hits, contexts)
    topic, choice, model, retrieval = analyze_semantics(text, fusion, during_test)
    return LanguageAnalysis(
        rag_retrieval=retrieval, topic_classification=topic, test_recommendation=choice,
        text=text,
        sentences=sentences,
        morphology=tokens,
        keywords=extract_keywords(tokens),
        linguistic_expressions=expressions,
        emotion_lexicon=hits, emotion_context=contexts,
        emotion_fusion=fusion,
        emotion_classification=emotion,
        modules={
            "morphology": "kiwi", "keywords": "rules", "linguistic_expressions": "rules",
            "emotion_lexicon": "maeum_v1" if hits is not None else None,
            "emotion_context": "rules" if contexts is not None else None,
            "emotion_fusion": "rules" if contexts is not None else None,
            "emotion_classification": emotion.model if emotion else None,
            "topic_classification": "cosine" if topic else None,
            "embeddings": model, "test_recommendation": "weighted" if choice.score is not None else None,
            "rag_retrieval": "e5" if retrieval.status in ("matched", "no_match") else None,
        },
    )


def analyze_message(text: str, *, during_test: bool = False) -> LanguageAnalysis | None:
    """채팅이나 자유 응답에서 번호만 전송한 경우 이전 문장 분석을 유지한다."""
    if re.fullmatch(r"\d+\s*번?(?:[\s,、/+]+[0-9]+\s*번?)*[.!]?", text):
        return None
    return analyze_text(text, during_test=during_test)
