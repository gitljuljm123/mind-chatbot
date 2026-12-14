"""원래 토큰을 건드리지 않고 문장 순서로 중복 없는 핵심 단어를 만든다."""

import json
from functools import cache

from backend.config import LINGUISTICS_DIR
from backend.nlp.morphology import Token, base_pos


@cache
def _stopwords() -> frozenset[str]:
    return frozenset(json.loads((LINGUISTICS_DIR / "stopwords.json").read_text(encoding="utf-8")))


def derived_word(first: Token, second: Token) -> str | None:
    if (first.pos in {"NNG", "NNP", "XR"} and base_pos(second.pos) in {"XSA", "XSV"}
            and first.end == second.start):
        return first.form + second.form + "다"
    return None


def extract_keywords(tokens: list[Token]) -> list[str]:
    words = {}
    for i, token in enumerate(tokens):
        pos = base_pos(token.pos)
        word = derived_word(token, tokens[i + 1]) if i + 1 < len(tokens) else None
        if word is None:
            if pos not in {"NNG", "NNP", "VV", "VA", "MAG", "VCN", "VX"}:
                continue
            if pos == "VX" and token.form not in {"싶", "않", "못하"}:
                continue
            word = token.lemma
        if word not in _stopwords():
            words[word] = None
    return list(words)
