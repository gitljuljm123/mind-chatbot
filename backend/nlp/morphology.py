"""Kiwi의 원래 형태소, 품사와 유니코드 코드 포인트 기준 원문 위치를 보존한다."""

from dataclasses import dataclass
from threading import Lock
from typing import Protocol

from kiwipiepy import Kiwi

_POS = {
    "NNG": "일반 명사", "NNP": "고유 명사", "NNB": "의존 명사", "NP": "대명사", "NR": "수사",
    "VV": "동사", "VA": "형용사", "VX": "보조 용언", "VCP": "긍정 지정사", "VCN": "부정 지정사",
    "MM": "관형사", "MAG": "일반 부사", "MAJ": "접속 부사", "IC": "감탄사",
    "JKS": "주격 조사", "JKC": "보격 조사", "JKG": "관형격 조사", "JKO": "목적격 조사",
    "JKB": "부사격 조사", "JKV": "호격 조사", "JKQ": "인용격 조사", "JX": "보조사", "JC": "접속 조사",
    "EP": "선어말 어미", "EF": "종결 어미", "EC": "연결 어미", "ETN": "명사형 전성 어미",
    "ETM": "관형형 전성 어미", "XPN": "체언 접두사", "XSN": "명사 파생 접미사",
    "XSV": "동사 파생 접미사", "XSA": "형용사 파생 접미사", "XSM": "부사 파생 접미사", "XR": "어근",
    "SF": "문장 종결 부호", "SP": "구분 부호", "SS": "따옴표·괄호", "SSO": "여는 부호",
    "SSC": "닫는 부호", "SE": "줄임표", "SO": "붙임표", "SW": "기타 기호", "SB": "순서 기호",
    "SL": "외국어", "SH": "한자", "SN": "숫자", "W_URL": "인터넷 주소", "W_EMAIL": "이메일",
    "W_HASHTAG": "해시태그", "W_MENTION": "멘션", "W_SERIAL": "일련번호", "W_EMOJI": "이모지",
    "Z_CODA": "덧붙은 받침", "Z_SIOT": "사이시옷",
}


def base_pos(pos: str) -> str:
    # 규칙·불규칙 용언은 비교할 때만 묶는다. 반환하는 pos에는 Kiwi 코드를 그대로 쓴다.
    return pos[:-2] if pos.endswith(("-I", "-R")) else pos


def pos_name(pos: str) -> str | None:
    name = _POS.get(base_pos(pos))
    if name and pos.endswith(("-I", "-R")):
        return name + (" (불규칙)" if pos.endswith("-I") else " (규칙)")
    return name


@dataclass(frozen=True, slots=True)
class Token:
    form: str
    pos: str
    pos_name: str | None
    start: int
    length: int
    lemma: str

    @property
    def end(self) -> int:
        return self.start + self.length


@dataclass(frozen=True, slots=True)
class Sentence:
    text: str
    start: int
    length: int
    token_start: int
    token_count: int


class MorphologicalAnalyzer(Protocol):
    def tokenize(self, text: str) -> list[Token]: ...


class KiwiAnalyzer:
    """프로세스에서 첫 사용 시 한 번만 준비하고 문장과 형태소를 한 번에 얻는다."""

    def __init__(self):
        self._kiwi = None
        self._lock = Lock()

    def dictionary_tokens(self, terms: list[str]) -> list[list[Token]]:
        """공개 사전의 초기 인덱싱에만 같은 Kiwi로 일괄 분석한다."""
        with self._lock:
            if self._kiwi is None:
                self._kiwi = Kiwi(num_workers=1)
            return [[Token(t.form, t.tag, pos_name(t.tag), t.start, t.len, t.lemma) for t in row]
                    for row in self._kiwi.tokenize(terms)]

    def analyze(self, text: str) -> tuple[list[Sentence], list[Token]]:
        with self._lock:
            if self._kiwi is None:
                self._kiwi = Kiwi(num_workers=1)
            parts = self._kiwi.split_into_sents(text, return_tokens=True, return_sub_sents=False)
        sentences, tokens = [], []
        for part in parts:
            sentences.append(Sentence(
                part.text, part.start, part.end - part.start, len(tokens), len(part.tokens)
            ))
            tokens.extend(Token(t.form, t.tag, pos_name(t.tag), t.start, t.len, t.lemma)
                          for t in part.tokens)
        return sentences, tokens

    def tokenize(self, text: str) -> list[Token]:
        return self.analyze(text)[1]


analyzer = KiwiAnalyzer()
