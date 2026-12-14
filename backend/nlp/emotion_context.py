"""형태소 위치에 따라 사전 일치별로 문맥 단서를 기록한다."""

import json
from functools import cache

from backend.nlp.emotion_lexicon import ROOT
from backend.schemas.language import EmotionContext

RULES = {"neg_pre", "neg_post", "boost", "soft", "contrast", "contrast_ec", "coexist_ec",
         "neg_hint", "time_change", "uncertain", "third_party"}
LINKS = {"intensifier": "boost", "mitigator": "soft", "contrast": "contrast"}


@cache
def rules():
    try:
        raw = json.loads((ROOT / "rules.json").read_text(encoding="utf8"))
        if not isinstance(raw, dict) or raw.keys() != RULES:
            return None
        if not all(isinstance(v, list) and v and all(isinstance(w, str) and w for w in v)
                   for v in raw.values()):
            return None
        return {name: set(values) for name, values in raw.items()}
    except (OSError, ValueError):
        return None


def analyze_context(text, sentences, tokens, expressions, hits):
    r = rules()
    if r is None or hits is None:
        return None
    existing = {e.token_indices[0]: e for e in expressions}
    forms = [t.form for t in tokens]
    output = []
    cursor = 0
    for sentence in sentences:
        left = sentence.token_start
        end = left + sentence.token_count
        subject = time = None
        while cursor < len(hits) and hits[cursor].token_indices[0] < end:
            hit = hits[cursor]
            cursor += 1
            i, j = hit.token_indices[0], hit.token_indices[-1] + 1
            right = min(end, hits[cursor].token_indices[0] if cursor < len(hits) else end)
            cues = {}

            def add(flag, value):
                values = cues.setdefault(flag, [])
                if value not in values:
                    values.append(value)

            # 시간·주체는 같은 문장 안에서만 이어진다. 새로운 주격이나 인용 경계에서 갱신한다.
            boundary = left
            for k in range(left, i):
                t = tokens[k]
                f = t.form
                next_pos = tokens[k+1].pos if k+1 < i else ""
                if t.pos in {"SF", "SP", "EF"} or (t.pos == "EC" and f in {"다고", "라고", "어서", "니까"}):
                    subject = time = None
                    boundary = k+1
                if t.pos == "EC" or (f in r["contrast"] and t.pos in {"MAJ", "MAG"}):
                    boundary = k+1
                if f in {"나", "저", "우리"} and t.pos == "NP":
                    subject = ("self", f)
                elif f in r["third_party"] and next_pos in {"JKS", "JX"}:
                    subject = ("third_party", f)
                elif next_pos == "JKS":
                    subject = None
                if t.pos in {"NNG", "MAG", "NP"}:
                    if f in {"어제", "예전", "아까", "그때", "당시", "과거"} or (
                            f == "전" and forms[k+1:k+3] == ["에", "는"]):
                        time = ("past", f)
                    elif f in (r["time_change"] | {"오늘", "요새"}) - {"전에는", "예전에는"}:
                        time = ("current", f)

            if subject:
                add(*subject)
            if hit.context_required:
                add("context", hit.term)
            if hit.internal_operator:
                add("internal_operator", hit.term)
            for k in range(boundary, i):
                if forms[k] in r["uncertain"] and tokens[k].pos in {"MAG", "MAJ"}:
                    add("uncertain", forms[k])

            # 기존 규칙에 잡힌 강조·완화와 사전의 동일 단서는 한 번만 사용한다.
            neg = []
            for k in range(i-1, max(boundary-1, i-6), -1):
                t = tokens[k]
                if t.pos not in {"MAG", "MAJ", "JX", "NNG", "NR"} or t.form in r["contrast"]:
                    break
                e = existing.get(k)
                if t.form in r["neg_pre"] and t.pos == "MAG":
                    neg.append(t.form)
                elif t.form in r["neg_hint"]:
                    add("neg_hint", t.form)
                elif e and e.type in {"intensifier", "mitigator"}:
                    add(LINKS[e.type], e.text)
                elif t.form in r["boost"]:
                    add("boost", t.form)
                elif t.form in r["soft"]:
                    add("soft", t.form)
                elif t.form == "도" and k > boundary and forms[k-1] + t.form in r["neg_hint"]:
                    add("neg_hint", forms[k-1] + t.form)
                else:
                    break

            # 오른쪽의 부정과 추측은 다음 일치·절·문장 경계를 넘지 않는다.
            past = None
            command = False
            for k in range(j, min(right, j+10)):
                t = tokens[k]
                f = t.form
                if t.pos in {"SP", "SF"}:
                    break
                if t.pos == "EP" and f in {"었", "았", "였"}:
                    past = f
                if t.pos == "EF" and f.startswith(("대", "래")):
                    add("reported", f)
                if t.pos == "EC" and f in {"다고", "라고", "다며"}:
                    add("reported", f)
                    break
                e = existing.get(k)
                if (t.pos == "EC" and k+2 < right and tokens[k+1].pos == "JX"
                        and f + " " + forms[k+2] in r["neg_post"]):
                    neg.append(text[t.start:tokens[k+2].end])
                    command |= forms[k+2] == "말"
                elif t.pos == "EC" and k+1 < right and " ".join(forms[k:k+2]) in r["neg_post"]:
                    neg.append(text[t.start:tokens[k+1].end])
                    command |= forms[k+1] == "말"
                elif t.pos == "EC" and e and e.type == "negation":
                    neg.append(e.text)
                elif t.pos == "VCN" and (k == j or forms[k-1] in {"은", "는", "ᆫ", "이", "가", "거", "것"}):
                    neg.append(t.lemma)
                elif f == "같" and k > j and forms[k-1] in {"것", "거"}:
                    add("uncertain", "것 같다")
                elif f in {"ᆫ지", "는지", "은지"} and k+1 < right and forms[k+1] == "모르":
                    add("uncertain", "지 모르다")
                    break
                elif t.pos == "EC" and f not in {"어", "아"}:
                    break
                elif t.pos in {"VV", "VA", "NNG", "EF"}:
                    break
            if neg:
                flag = "review_negation" if len(neg) > 1 or command or hit.internal_operator else "negated"
                for cue in neg:
                    add(flag, cue)
            when = ("past", past) if past else time
            if when:
                add(*when)

            # 절을 잇는 단서는 양쪽 표현에서 각각 한 번 표시한다.
            for k in (*range(left, i), *range(j, right)):
                t = tokens[k]
                e = existing.get(k)
                if e and e.type == "contrast":
                    add("contrast", e.text)
                elif (t.pos == "EC" and t.form in r["contrast_ec"]) or (
                        t.form in r["contrast"] and t.pos in {"MAG", "MAJ", "NNG"}):
                    add("contrast", t.form)
                elif t.pos == "EC" and t.form in r["coexist_ec"]:
                    add("coexist", t.form)
            output.append(EmotionContext(start=hit.start, flags=list(cues), cues=cues,
                                         time=when[0] if when else "unknown",
                                         subject=subject[0] if subject else "unknown"))
            left = j
    return output
