"""Search only the project's public reference notes. Never cache user queries."""
import json
import re
from functools import cache
from threading import Lock
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, field_validator

from backend.config import ROOT_DIR
from backend.nlp.embeddings import SemanticIndex
from backend.schemas.language import Reference, Retrieval
from backend.services.safety import is_crisis

KNOWLEDGE = ROOT_DIR / "data/psychology/psychology_knowledge.json"
MIN_BEST = 0.862
MIN_RELATED = 0.858
MAX_GAP = 0.018
_lock = Lock()
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Terms = Annotated[list[Text], Field(min_length=1)]


class Note(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: Text = Field(pattern=r"^[a-z0-9_]+$")
    approach: Text
    concept_name: Text
    core_concept: Text
    search_description: Text
    applicable_situations: Terms
    keywords: Terms
    related_emotions: Terms
    related_topics: Terms
    is_synthetic_example: Literal[True]
    user_utterance_example: Text
    chatbot_response_example: Text
    application_precautions: Text
    author_or_institution: Text
    source_title: Text
    official_url: HttpUrl

    @field_validator("official_url")
    @classmethod
    def safe_url(cls, url):
        if url.scheme != "https" or url.username or url.password:
            raise ValueError("Expected an HTTPS reference")
        return url

    def passage(self):
        return " ".join([self.concept_name, self.search_description, *self.applicable_situations,
                         *self.keywords, *self.related_topics, *self.related_emotions, self.core_concept])


@cache
def load_notes(path=KNOWLEDGE):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    notes = {}
    for row in rows:
        note = Note.model_validate(row)
        if note.id in notes:
            raise ValueError("Duplicate knowledge ID")
        notes[note.id] = note
    if not notes:
        raise ValueError("Empty knowledge file")
    return notes


@cache
def _index(encoder):
    notes = tuple(load_notes().values())
    return notes, SemanticIndex(encoder, [note.passage() for note in notes])


def retrieve(text, encoder, query, during_test=False):
    if during_test or is_crisis(text):
        return Retrieval(status="skipped", reason="테스트 답변 또는 안전 안내가 우선인 대화예요.")
    compact = re.sub(r"[\W_]+", "", text.lower())
    if len(compact) < 4 or re.fullmatch(
        r"(안녕(하세요|하십니까|하세용)?|반가워요?|고마워요?|감사합니다|좋은아침이에요|하이|hello|hi)+", compact
    ):
        return Retrieval(status="skipped", reason="인사나 짧은 표현이라 자료를 검색하지 않았어요.")
    try:
        with _lock:
            notes, index = _index(encoder)
        ranked = index.search(query, 3)
        best = ranked[0][1]
        matches = []
        for i, score in ranked:
            if best < MIN_BEST or score < MIN_RELATED or best - score > MAX_GAP:
                break
            note = notes[i]
            matches.append(Reference(
                id=note.id, title=note.concept_name, approach=note.approach, cosine=score,
                source_title=note.source_title, author=note.author_or_institution,
                url=str(note.official_url),
            ))
        if len(matches) < 2:
            return Retrieval(status="no_match", reason="검색했지만 충분히 관련된 자료가 부족해요.")
        return Retrieval(status="matched", matches=matches)
    except Exception:
        # Bad local content / native runtime failure must not break existing NLP.
        return Retrieval(status="unavailable", reason="심리학 자료를 검색할 수 없어요.")


def prompt_notes(retrieval):
    if not retrieval or retrieval.status != "matched":
        return []
    result = []
    for hit in retrieval.matches[:3]:
        note = load_notes()[hit.id]
        result.append({
            "id": note.id, "개념": note.concept_name, "요점": note.core_concept[:180],
            "유의점": note.application_precautions[:100],
            "창작 예시": {"발화": note.user_utterance_example[:100], "응답": note.chatbot_response_example[:150]},
        })
    return result
