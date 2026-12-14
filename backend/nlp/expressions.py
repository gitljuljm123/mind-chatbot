"""문장 안에서 형태소와 품사가 일치하는 표현만 찾는다. 감정이나 극성은 추론하지 않는다."""

import json
from collections import defaultdict
from functools import cache
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.config import LINGUISTICS_DIR
from backend.nlp.keywords import derived_word
from backend.nlp.morphology import Sentence, Token, base_pos
from backend.schemas.language import Expression


class Rule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["negation", "intensifier", "mitigator", "contrast", "time", "frequency"]
    forms: list[str] = Field(default_factory=list)
    pos: list[str] = Field(default_factory=list)
    pattern: list[str] = Field(default_factory=list)
    normalized: str | None = None
    target: Literal["next", "previous"] | None = None

    @model_validator(mode="after")
    def validate_matcher(self) -> Self:
        if self.pattern:
            if self.forms or self.pos or any("/" not in part for part in self.pattern):
                raise ValueError("연속 표현에는 형태소/품사 패턴만 지정하세요.")
        elif not self.forms or not self.pos:
            raise ValueError("단일 표현에는 형태소와 품사가 모두 필요합니다.")
        return self


@cache
def _rules():
    index = defaultdict(list)
    for name in ("negations", "intensifiers", "contrast", "time_expressions"):
        source = (LINGUISTICS_DIR / f"{name}.json").read_text(encoding="utf-8")
        for row in json.loads(source):
            rule = Rule.model_validate(row)
            if rule.pattern:
                index[rule.pattern[0]].append((rule.pattern, rule))
            else:
                for form in rule.forms:
                    for pos in rule.pos:
                        key = f"{form}/{pos}"
                        index[key].append(([key], rule))
    for options in index.values():
        options.sort(key=lambda item: -len(item[0]))
    return dict(index)


def _target(tokens: list[Token], start: int, end: int, direction: str | None) -> str | None:
    # 인접한 용언만 후보로 둔다. 명사구, 조사, 문장부호, 다른 절은 건너뛰지 않는다.
    if direction == "previous" and start:
        prev = tokens[start - 1]
        if start >= 2 and (word := derived_word(tokens[start - 2], prev)):
            return word
        if base_pos(prev.pos) in {"VV", "VA", "VX"}:
            return prev.lemma
    if direction == "next":
        for i in range(end, min(end + 3, len(tokens))):
            token = tokens[i]
            if token.pos == "MAG":
                continue
            if base_pos(token.pos) in {"VV", "VA"}:
                return token.lemma
            if i + 1 < len(tokens):
                return derived_word(token, tokens[i + 1])
            break
    return None


def detect_expressions(text: str, sentences: list[Sentence], tokens: list[Token]) -> list[Expression]:
    found = []
    rules = _rules()
    for sentence in sentences:
        offset = sentence.token_start
        chunk = tokens[offset:offset + sentence.token_count]
        keys = [f"{t.form}/{base_pos(t.pos)}" for t in chunk]
        i = 0
        while i < len(chunk):
            for pattern, rule in rules.get(keys[i], ()):
                end = i + len(pattern)
                if keys[i:end] != pattern:
                    continue
                first = chunk[i]
                if rule.type == "negation" and first.pos != "MAG":
                    while end < len(chunk) and chunk[end].pos in {"EP", "EF"}:
                        end += 1
                last = chunk[end - 1]
                found.append(Expression(
                    type=rule.type, text=text[first.start:last.end],
                    normalized=rule.normalized or first.lemma,
                    start=first.start, length=last.end - first.start,
                    token_indices=list(range(offset + i, offset + end)),
                    target=_target(chunk, i, end, rule.target),
                ))
                # '고 싶지 않다' 안의 '지 않다', '않다'를 다시 세지 않는다.
                i = end
                break
            else:
                i += 1
    return found
