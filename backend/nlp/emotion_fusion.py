"""세부 레이블의 의미 대응만 비교한다. SVM 원점수와 사전 태그를 보존한다."""

import json
from functools import cache

from backend.config import EMOTIONS_DIR
from backend.nlp.emotion_features import label_names
from backend.schemas.language import EmotionFusion

NOTES = {
    "negated": "부정된 표현", "review_negation": "부정 범위 확인 필요",
    "third_party": "다른 사람의 감정일 가능성", "reported": "전해 들은 표현",
    "past": "과거 표현", "uncertain": "추정 또는 불확실한 표현",
    "context": "문맥 확인 필요", "boost": "강조", "soft": "완화", "contrast": "대조",
}
EXCLUDE = {"negated", "review_negation", "third_party", "reported", "past", "uncertain"}


@cache
def mapping():
    try:
        data = json.loads((EMOTIONS_DIR / "emotion_mapping.json").read_text(encoding="utf8"))
        allowed = set(label_names()) - {"없음"}
        if isinstance(data, dict) and all(isinstance(v, list) and set(v) <= allowed for v in data.values()):
            return data
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def fuse(model, hits, contexts):
    links = mapping()
    predicted = set(model.labels) - {"없음"} if model else set()
    candidates, matched, reasons = {}, {}, {}
    comparable = False
    evidence_sets = []
    for hit, ctx in zip(hits or [], contexts or []):
        for flag in ctx.flags:
            if flag in NOTES:
                reasons[f"‘{hit.term}’ · {NOTES[flag]}"] = None
        if EXCLUDE.intersection(ctx.flags):
            continue
        evidence_sets.append(set(hit.labels))
        for tag, name in zip(hit.labels, hit.emotions):
            candidates[name] = None
            labels = (links or {}).get(tag, [])
            comparable |= bool(labels)
            if predicted.intersection(labels):
                matched[name] = None

    if hits is None:
        status = "lexicon_unavailable"
    elif contexts is None:
        status = "context_unavailable"
    elif model is None:
        status = "model_unavailable"
    elif hits and not candidates:
        status = "withheld"
    elif not candidates:
        status = "model_only" if predicted else "insufficient"
    elif not predicted:
        status = "lexicon_only"
    elif links is None or not comparable:
        status = "unmapped"
    else:
        status = "overlap" if matched else "different"

    if hits is None or contexts is None:
        summary = "사전 또는 문맥 자료를 사용할 수 없어 종합 판단을 보류했어요."
    elif not hits:
        summary = "직접 확인한 감정 표현이 없어 현재 감정을 판단하기 어려워요."
    elif not candidates:
        summary = "표현의 주체나 시점, 문장 맥락을 고려해 현재 감정 판단을 보류했어요."
    elif matched:
        summary = "사전과 모델이 함께 제시한 후보는 " + ", ".join(matched) + "입니다."
    else:
        summary = "사전에서 관련 표현을 찾았어요. 문맥과 함께 살펴보세요."
    if hits and contexts:
        for flag, message in (
            ("review_negation", "부정이 겹치거나 범위가 모호해 해석을 보류했어요."),
            ("negated", "부정 표현이 있어 현재 감정 후보에서 제외했어요."),
            ("third_party", "다른 사람을 가리킬 수 있어 구분했어요."),
            ("past", "과거 시점의 표현은 따로 구분했어요."),
            ("uncertain", "추측이 담겨 있어 판단을 보류했어요."),
            ("soft", "완화 표현이 함께 쓰였어요."),
            ("boost", "강조 표현이 함께 쓰였어요."),
            ("context", "여러 의미가 가능해 문맥 확인이 필요해요."),
        ):
            pair = next(((h, c) for h, c in zip(hits, contexts) if flag in c.flags), None)
            if pair:
                hit, ctx = pair
                cue = " · ".join(ctx.cues[flag])
                detail = hit.term if cue == hit.term else f"{hit.term} · {cue}"
                summary += f" {message} ({detail})"
                break
    # 하나의 다의적인 어휘만으로 여러 감정을 동시에 표현했다고 추정하지 않는다.
    mixed = len(evidence_sets) > 1 and not set.intersection(*evidence_sets)
    return EmotionFusion(comparison=status, candidates=list(candidates), matched=list(matched),
                         mixed=mixed, reasons=list(reasons), summary=summary)
