"""Stateless scoring for one utterance. Session eligibility stays in the browser."""
import re
from functools import cache
from threading import Lock

from backend.nlp.embeddings import MODEL, SemanticIndex, get_encoder
from backend.nlp.topics import TopicIndex, settings
from backend.rag.retrieval import retrieve
from backend.schemas.language import Recommendation, Retrieval
from backend.services.safety import is_crisis
from backend.services.test_catalog import load_tests

SMALL_TALK = re.compile(r"날씨|점심|아침밥|저녁밥|맛있|맛있었|밥먹|메뉴|몇시|기온|미세먼지")
DECLINE = re.compile(r"(?:추천|테스트)(?:은|는|을|를|좀)?(?:하지마|하지말|그만|싫|괜찮|안할|안해|나중|필요없|원하지않|말아|받기싫)|^나중에할게")
INTEREST = re.compile(r"궁금|싶|고민|어떻|할까|뭘|고르|골라|찾아|찾고|알고|돌아보|추천|테스트|힘들|지쳐|어려|스트레스")
_lock = Lock()


def passage(test):
    return " ".join([test.title, test.intro, test.category, *test.keywords,
                     *test.emotions, *test.topics, test.search_description or ""])


@cache
def _topics(encoder):
    return TopicIndex(encoder)


@cache
def _catalog(encoder):
    tests = tuple(load_tests().values())
    return tests, SemanticIndex(encoder, [passage(test) for test in tests])


def combine(cosine, topic, emotion):
    cfg = settings()
    semantic = (cosine - cfg["semantic_floor"]) / (cfg["semantic_ceiling"] - cfg["semantic_floor"])
    parts = {"semantic": max(0., min(1., semantic)), "topic": topic, "emotion": emotion}
    valid = {k: cfg["weights"][k] for k, v in parts.items() if v is not None}
    total = sum(valid.values())
    weights = {k: v / total for k, v in valid.items()}
    score = sum(parts[k] * w for k, w in weights.items())
    return Recommendation(cosine=cosine, score=score, components=parts, weights=weights)


def explanation(topic, matches):
    # Only facts used for ranking. A future response generator can reuse these.
    reasons = []
    if topic:
        reasons.append(f"‘{topic}’ 주제")
    if matches:
        reasons.append("·".join(sorted(matches)) + " 관련 표현")
    if reasons:
        return "말씀하신 내용과 잘 어울릴 것 같아요. " + ", ".join(reasons) + ("을" if matches else "를") + " 참고했어요."
    return "말씀하신 내용과 테스트 소개가 비슷해서 골랐어요."


def recommend(text, fusion, topic, keywords, tests, scores):
    compact = re.sub(r"[\W_]+", "", text.lower())
    if is_crisis(text):
        return Recommendation(hold_reason="위기 가능성이 있는 표현으로 추천을 보류했어요.")
    if DECLINE.search(compact):
        return Recommendation(declined=True, hold_reason="추천을 원하지 않으셔서 쉬어 갈게요.")
    if not tests:
        return Recommendation(hold_reason="추천할 테스트가 없어요.")
    if fusion.comparison == "withheld":
        return Recommendation(hold_reason="감정의 주체나 시점, 부정 표현을 고려해 추천을 보류했어요.")
    explicit = "테스트" in compact and ("추천" in compact or "해보" in compact)
    if not explicit and SMALL_TALK.search(compact) and not INTEREST.search(compact):
        return Recommendation(hold_reason="일상 대화에서는 추천을 쉬어 갈게요.")
    if not topic.primary and not explicit:
        return Recommendation(hold_reason="주제 판단을 보류했어요.")
    if not (fusion.candidates or INTEREST.search(compact)):
        return Recommendation(hold_reason="일반 대화에서는 추천을 쉬어 갈게요.")

    cfg = settings()
    aliases = cfg["emotion_aliases"]
    emotions = set(fusion.candidates)
    ranked = []
    for test, cosine in zip(tests, scores):
        linked = keywords.intersection([*test.topics, *test.keywords])
        matches = emotions.intersection(aliases.get(e, e) for e in test.emotions)
        fit = float(bool(linked)) if topic.primary and test.topics else None
        feel = float(bool(matches)) if emotions and test.emotions else None
        choice = combine(float(cosine), fit, feel)
        ranked.append((choice, test, matches))
    choice, test, matches = max(ranked, key=lambda item: item[0].score)
    if choice.cosine < cfg["min_test_cosine"] or choice.score < cfg["min_score"]:
        choice.hold_reason = "대화와 충분히 가까운 테스트를 찾지 못했어요."
    else:
        choice.test_id = test.id
        choice.title = test.title
        choice.reason = explanation(topic.primary if choice.components["topic"] else None, matches)
    return choice


def analyze_semantics(text, fusion, during_test=False):
    """No user input or query vector is retained after this call."""
    if is_crisis(text):
        return (None, Recommendation(hold_reason="위기 가능성이 있는 표현으로 추천을 보류했어요."),
                None, Retrieval(status="skipped", reason="안전 안내를 우선해 검색을 생략했어요."))
    unavailable = Retrieval(status="unavailable", reason="문장 임베딩 미연결로 검색을 쉬어 갈게요.")
    offline = Recommendation(hold_reason="문장 임베딩 모델이 연결되지 않았어요.")
    try:
        encoder = get_encoder()
        if encoder is None:
            return None, offline, None, unavailable
        query = encoder.query(text)
    except Exception:
        return None, offline, None, unavailable
    retrieval = retrieve(text, encoder, query, during_test)
    try:
        with _lock:
            topics = _topics(encoder)
        result = topics.classify(query)
    except Exception:
        return None, Recommendation(hold_reason="주제 자료를 사용할 수 없어요."), MODEL, retrieval
    if during_test:
        return result, Recommendation(hold_reason="테스트 진행 중이에요."), MODEL, retrieval
    try:
        with _lock:
            tests, index = _catalog(encoder)
        choice = recommend(text, fusion, result, topics.keywords.get(result.primary, set()),
                           tests, index.scores(query))
    except Exception:
        choice = Recommendation(hold_reason="추천 자료를 사용할 수 없어요.")
    return result, choice, MODEL, retrieval
