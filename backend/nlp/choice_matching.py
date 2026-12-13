"""선택지 번호와 문구를 찾는 보수적인 규칙. 해석이 불확실하면 다시 묻는다."""

import re
import unicodedata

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
    if len(candidates) != 1:
        raise ValueError(RETRY)
    return candidates.pop()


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
