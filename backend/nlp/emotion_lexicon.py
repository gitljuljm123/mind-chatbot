"""프로젝트 사전 v1.0의 공개 어휘만 색인하고 문장별로 긴 형태소열부터 찾는다."""

import json
import logging
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from threading import Lock

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

from backend.config import EMOTIONS_DIR
from backend.nlp.morphology import Sentence, Token, analyzer, base_pos
from backend.schemas.language import LexiconHit

ROOT = EMOTIONS_DIR / "maeum_v1"
_lock = Lock()
_log = logging.getLogger(__name__)


class Entry(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str = Field(min_length=1)
    term: str = Field(min_length=1)
    kind: Literal["noun", "predicate", "phrase"]
    labels: list[str] = Field(min_length=1)
    context_required: bool
    internal_operator: bool = False


@dataclass
class Dictionary:
    names: dict[str, str]
    index: dict


def key(token: Token):
    form, pos = token.form, base_pos(token.pos)
    if pos in ("NNP", "NNG") or (pos == "NP" and form == "아무것"):
        pos = "N"
    if pos in ("XSA", "XSV") or (form in ("하", "되") and pos == "VV"):
        pos = "X"
    if pos.startswith("J") and form in ("가", "이", "을", "를"):
        form = "@"
    return form, pos


def build_dictionary() -> Dictionary:
    data = json.loads((ROOT / "lexicon.json").read_text(encoding="utf8"))
    names = data["labels"]
    entries = [Entry.model_validate(row) for row in data["entries"]]
    if (data["version"] != "1.0" or len({e.id for e in entries}) != len(entries)
            or not entries or not isinstance(names, dict) or len(names) != 22
            or not all(isinstance(n, str) and n.strip() for n in names.values())
            or any(set(e.labels) - names.keys() for e in entries)):
        raise ValueError("사전 규격 오류")
    index = defaultdict(list)
    for entry, tokens in zip(entries, analyzer.dictionary_tokens([e.term for e in entries]), strict=True):
        if entry.kind != "noun":
            while tokens and tokens[-1].pos in ("EF", "EC", "EP"):
                tokens.pop()
        if not tokens:
            raise ValueError("빈 형태소열")
        seq = tuple(map(key, tokens))
        variants = [seq]
        if entry.kind == "predicate" and entry.term.endswith("하다"):
            root = entry.term[:-2]
            variants.extend(((root, pos), ("하", "X")) for pos in ("N", "XR"))
            variants.extend(((root + "하", pos),) for pos in ("VA", "VV"))
        # Kiwi가 보어 조사를 분리한 경우에도 등록된 '되다' 파생형만 허용한다.
        if entry.kind == "predicate" and len(seq) == 2 and seq[-1] == ("되", "X"):
            variants.append((seq[0], ("@", "JKC"), seq[-1]))
        for pattern in dict.fromkeys(variants):
            index[pattern[0]].append((pattern, entry))
    for options in index.values():
        options.sort(key=lambda item: -len(item[0]))
    return Dictionary(names, dict(index))


@cache
def _load() -> Dictionary | None:
    try:
        return build_dictionary()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError):
        _log.warning("감정 어휘 사전 미연결. 자료를 확인하고 재시작하세요.")
        return None


def dictionary():
    with _lock:
        return _load()


def detect(text: str, sentences: list[Sentence], tokens: list[Token]) -> list[LexiconHit] | None:
    lex = dictionary()
    if lex is None:
        return None
    keys = tuple(map(key, tokens))
    hits = []
    for sentence in sentences:
        i = sentence.token_start
        end = i + sentence.token_count
        while i < end:
            for pattern, entry in lex.index.get(keys[i], ()):
                j = i + len(pattern)
                if j > end or keys[i:j] != pattern:
                    continue
                if entry.kind == "noun" and j < end and tokens[j].pos.startswith("XS"):
                    continue
                if entry.term == "화" and (j == end or tokens[j].form not in {"가", "를", "나", "내", "도"}):
                    continue
                start, stop = tokens[i].start, tokens[j-1].end
                hits.append(LexiconHit(
                    **entry.model_dump(), emotions=[lex.names[tag] for tag in entry.labels],
                    text=text[start:stop], start=start, length=stop-start, token_indices=list(range(i, j)),
                    evidence=" + ".join(t.form + "/" + t.pos for t in tokens[i:j]),
                ))
                i = j
                break
            else:
                i += 1
    return hits
