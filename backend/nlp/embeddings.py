"""Local E5 inference. Cache only the model and caller-owned public indexes."""
from collections.abc import Sequence
from functools import cache
from threading import Lock
from typing import Literal

import numpy as np

from backend.config import ROOT_DIR

MODEL = "intfloat/multilingual-e5-small"
MODEL_DIR = ROOT_DIR / ".cache" / "multilingual-e5-small"
Role = Literal["query", "passage"]
_lock = Lock()


def cosine(a, b) -> float:
    a, b = np.asarray(a), np.asarray(b)
    scale = np.linalg.norm(a) * np.linalg.norm(b)
    if not scale:
        raise ValueError("Zero length vector")
    return float(np.clip(a @ b / scale, -1, 1))


class SentenceEncoder:
    def __init__(self, directory=MODEL_DIR):
        from onnxruntime import InferenceSession, SessionOptions
        from tokenizers import Tokenizer

        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("<pad>"), pad_token="<pad>")
        options = SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = InferenceSession(str(directory / "model.onnx"), options,
                                        providers=["CPUExecutionProvider"])

    def encode(self, texts: Sequence[str], role: Role = "query") -> np.ndarray:
        if role not in ("query", "passage") or isinstance(texts, str):
            raise ValueError("Expected a batch and an E5 role")
        vectors = np.empty((len(texts), 384), dtype=np.float32)
        for start in range(0, len(texts), 8):
            batch = self.tokenizer.encode_batch([f"{role}: {s}" for s in texts[start:start + 8]])
            mask = np.array([t.attention_mask for t in batch], dtype=np.int64)
            hidden, = self.session.run(["last_hidden_state"], {
                "input_ids": np.array([t.ids for t in batch], dtype=np.int64),
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(mask),
            })
            pooled = (hidden * mask[..., None].astype(np.float32)).sum(axis=1)
            pooled /= mask.sum(axis=1, keepdims=True)
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            if not np.all(np.isfinite(norms) & (norms > 0)):
                raise ValueError("Invalid E5 output")
            vectors[start:start + len(batch)] = pooled / norms
        return vectors

    def query(self, text: str) -> np.ndarray:
        return self.encode([text])[0]


@cache
def _load():
    if not (MODEL_DIR / "model.onnx").is_file():
        return None
    try:
        return SentenceEncoder()
    except Exception:
        # Native DLL and ONNX errors also need to leave the chat available.
        return None


def get_encoder():
    with _lock:
        return _load()


class SemanticIndex:
    """Use query/query for symmetric similarity, query/passage for retrieval."""
    def __init__(self, encoder: SentenceEncoder, texts: Sequence[str], role: Role = "passage"):
        self.matrix = encoder.encode(texts, role)
        self.matrix.setflags(write=False)

    def scores(self, normalized_query: np.ndarray) -> np.ndarray:
        return np.clip(self.matrix @ normalized_query, -1, 1)

    def search(self, normalized_query: np.ndarray, limit: int = 3):
        scores = self.scores(normalized_query)
        return [(int(i), float(scores[i])) for i in np.argsort(-scores)[:limit]]
