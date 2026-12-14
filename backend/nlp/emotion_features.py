"""학습과 서비스에서 같은 Kiwi 토큰을 같은 순서로 벡터화한다."""

import json
from collections.abc import Sequence
from importlib.metadata import version
from platform import python_version

from backend.config import EMOTIONS_DIR
from backend.nlp.morphology import Token, base_pos

PREPROCESSING = {
    "version": 1,
    "pos": [
        "NNG", "NNP", "NNB", "NP", "NR", "XR", "VV", "VA", "VX", "VCN",
        "MAG", "MAJ", "IC", "XSA", "XSV", "XSM", "EC", "EF", "SL", "SH",
        "SF", "SE", "SW", "W_EMOJI", "Z_CODA",
    ],
}
_KEPT = frozenset(PREPROCESSING["pos"])


def emotion_features(tokens: Sequence[Token]) -> str:
    # 파생 어근과 접미사는 각각 남겨 명사와 활용형이 어근을 공유하게 한다.
    return " ".join(f"{t.lemma}/{base_pos(t.pos)}" for t in tokens if base_pos(t.pos) in _KEPT)


def runtime_versions() -> dict[str, str]:
    packages = ("kiwipiepy", "kiwipiepy_model", "scikit-learn", "numpy", "scipy", "joblib")
    return {"python": python_version(), **{p: version(p) for p in packages}}


def label_names() -> list[str]:
    table = json.loads((EMOTIONS_DIR / "kote_labels.json").read_text(encoding="utf-8"))
    names = [table[str(i)] for i in range(44)]
    if len(table) != 44 or len(set(names)) != 44 or names[24] != "없음":
        raise ValueError("KOTE 레이블 설정을 확인하세요.")
    return names


def group_mapping(names: list[str]) -> dict[str, str]:
    groups = json.loads((EMOTIONS_DIR / "emotion_groups.json").read_text(encoding="utf-8"))
    result = {}
    for group, labels in groups.items():
        if not group.strip() or not isinstance(labels, list) or not labels:
            raise ValueError("그룹 이름과 레이블 목록이 필요합니다.")
        for label in labels:
            if label in result:
                raise ValueError("감정 그룹에 중복된 레이블이 있습니다.")
            result[label] = group
    if result.keys() != set(names) or groups[result["없음"]] != ["없음"]:
        raise ValueError("모든 레이블을 한 번씩 배정하고 '없음'은 독립 그룹으로 두세요.")
    return result
