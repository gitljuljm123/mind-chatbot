"""선택지 번호와 문구를 찾는 보수적인 규칙. 해석이 불확실하면 다시 묻는다."""

import re
import unicodedata
from functools import lru_cache

from backend.nlp.expressions import detect_expressions
from backend.nlp.morphology import Token, analyzer, base_pos
from backend.schemas.psychology_test import Question

RETRY = "선택을 확인하기 어려워요. 원하는 선택지의 번호나 이름을 다시 적어 주세요."


def _normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


# 선택지 앞뒤의 한정된 표현만 허용해 부정문이나 다른 문장을 오인하지 않는다.
_PREFIX = re.compile(r"^(?:(?:저는|전|나는|난|제가|저|저도|오늘은|그럼)\s+)+")
_SUFFIX = re.compile(
    r"(?:을|를|이|가|으로|로)?\s*(?:선택(?:할게요|하겠습니다|합니다|해요|할래요)?|"
    r"고를게요|고르겠습니다|할래요|할게요|좋아요|좋겠어요|입니다|이에요|예요|이요|요)?$"
)


def _match_one(part: str, question: Question) -> int:
    part = part.strip().rstrip(".!~ ")
    # 선택지 자체가 '오늘은', '저는' 등으로 시작할 수도 있다.
    stripped = _PREFIX.sub("", part)
    candidates = set()
    number = re.match(r"^([0-9]+)\s*번?", stripped)
    if number and _SUFFIX.fullmatch(stripped[number.end():]):
        candidates.add(int(number[1]))
    for index, choice in enumerate(question.choices, 1):
        for phrase in (choice.text, *choice.aliases):
            phrase = _normalize(phrase).rstrip(".!~ ")
            if phrase and any(
                text.startswith(phrase) and _SUFFIX.fullmatch(text[len(phrase):])
                for text in (part, stripped)
            ):
                candidates.add(index)
    if not candidates and question.max_select == 1:
        return _match_intent(stripped, question)
    if len(candidates) != 1:
        raise ValueError(RETRY)
    return candidates.pop()


def _action_key(tokens: list[Token]) -> tuple[str, ...]:
    # '산책하기'와 '산책', '친구 만나기'와 '친구를 만나'를 같은 동작으로 비교한다.
    if tokens and tokens[-1].pos == "ETN" and tokens[-1].form == "기":
        tokens = tokens[:-1]
    if len(tokens) >= 2 and tokens[-1].form == "하" and tokens[-1].pos in {"XSV", "VV"}:
        tokens = tokens[:-1]
    return tuple(t.form for t in tokens if t.pos not in {"JKO", "JX"})


@lru_cache(maxsize=512)
def _choice_key(phrase: str) -> tuple[str, ...]:
    # 공개 JSON의 선택지와 별칭만 캐시한다. 사용자 문장은 이 함수로 전달하지 않는다.
    return _action_key(analyzer.tokenize(phrase))


def _match_intent(text: str, question: Question) -> int:
    """명시적인 희망·선택 표현만 떼고 남은 전체 동작이 일치해야 한다."""
    if not text or re.search(r"[\d?]", text):
        raise ValueError(RETRY)
    sentences, tokens = analyzer.analyze(text)
    if len(sentences) != 1 or not tokens:
        raise ValueError(RETRY)
    expressions = detect_expressions(text, sentences, tokens)
    if any(e.type == "negation" for e in expressions):
        raise ValueError(RETRY)
    if any(t.pos in {"SF", "SP"} or t.form in {"싫", "별로", "말"} for t in tokens):
        raise ValueError(RETRY)

    # 종결형까지 확인한다. 과거의 진술, 의문, 임의의 절을 잘라 선택으로 간주하지 않는다.
    last = tokens[-1]
    if last.pos == "EF" and last.form in {"ᆯ래요", "ᆯ래", "ᆯ게요", "을래요", "을게요"}:
        tokens = tokens[:-1]
        if len(tokens) >= 2 and [t.form for t in tokens[-2:]] == ["선택", "하"]:
            tokens = tokens[:-2]
    elif (len(tokens) >= 3 and last.pos == "EF" and last.form in {"어요", "어", "습니다"}
          and [(t.form, base_pos(t.pos)) for t in tokens[-3:-1]] == [("고", "EC"), ("싶", "VX")]):
        tokens = tokens[:-3]
    elif any(t.pos not in {"NNG", "NNP", "VV", "VA", "JKB", "JKO", "XSV", "ETN"} for t in tokens):
        raise ValueError(RETRY)

    def resolve(action: list[Token]) -> int:
        key = _action_key(action)
        matches = {i for i, choice in enumerate(question.choices, 1)
                   if key and any(key == _choice_key(p) for p in (choice.text, *choice.aliases))}
        if len(matches) != 1:
            raise ValueError(RETRY)
        return matches.pop()

    for i, token in enumerate(tokens):
        if token.form == "보다" and token.pos == "JKB":
            right = i + 1
            if right < len(tokens) and tokens[right].pos == "JX" and tokens[right].form == "는":
                right += 1
            # 비교 양쪽이 각각 다른 선택지이고 뒤에 선택 의사가 있을 때만 확정한다.
            if last.pos != "EF" or right == len(tokens):
                raise ValueError(RETRY)
            before, after = resolve(tokens[:i]), resolve(tokens[right:])
            if before == after:
                raise ValueError(RETRY)
            return after
    return resolve(tokens)


def recognize_choices(text: str, question: Question) -> list[int]:
    text = _normalize(text)
    # 문구 자체에 쉼표 등이 있으면 전체 문구를 먼저 확인한다.
    try:
        return [_match_one(text, question)]
    except ValueError:
        if question.max_select == 1:
            raise
    if re.fullmatch(r"[0-9]+(?:번)?(?:\s+[0-9]+(?:번)?)+", text):
        parts = text.split()
    else:
        parts = re.split(r"[,、/+]|(?:\s+그리고\s+)|(?:와|과|하고)\s+", text)
    return [_match_one(part, question) for part in parts]
