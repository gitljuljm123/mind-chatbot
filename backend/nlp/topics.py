"""Compare a query to the closest examples of each topic, not to its name."""
import json
from functools import cache

import numpy as np

from backend.config import ROOT_DIR
from backend.nlp.embeddings import SemanticIndex
from backend.schemas.language import TopicAnalysis, TopicScore

DIRECTORY = ROOT_DIR / "data" / "topics"


@cache
def settings():
    return json.loads((DIRECTORY / "settings.json").read_text(encoding="utf-8"))


class TopicIndex:
    def __init__(self, encoder):
        rows = json.loads((DIRECTORY / "topics.json").read_text(encoding="utf-8"))
        self.keywords = {t["name"]: {t["name"], *t["keywords"]} for t in rows}
        self.groups = np.cumsum([len(t["examples"]) for t in rows])[:-1]
        self.index = SemanticIndex(encoder, [s for t in rows for s in t["examples"]], "query")

    def classify(self, query):
        cfg = settings()
        groups = np.split(self.index.scores(query), self.groups)
        scores = {name: float(np.sort(values)[-cfg["top_k"]:].mean())
                  for name, values in zip(self.keywords, groups)}
        top = [TopicScore(name=k, cosine=scores[k])
               for k in sorted(scores, key=scores.get, reverse=True)[:3]]
        reason = None
        if top[0].cosine < cfg["min_similarity"]:
            reason = "대표 문장과의 유사도가 낮아요."
        elif top[0].cosine - top[1].cosine < cfg["min_margin"]:
            reason = "상위 두 주제의 유사도가 비슷해요."
        return TopicAnalysis(primary=None if reason else top[0].name, scores=scores,
                             top3=top, hold_reason=reason)
