"""KOTE 원본 분할과 레이블 순서를 확인한다. 오류 메시지에 원문을 싣지 않는다."""

import ast
import csv
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

SPLITS = ("train", "val", "test")


@dataclass
class Split:
    texts: list[str]
    labels: list[list[int]]
    clean_indices: list[int]
    stats: dict


def check_readme(root: Path, names: list[str]) -> None:
    readme = (root / "README.md").read_text(encoding="utf-8-sig")
    for marker in ("정서 레이블 종류", "LABELS ="):
        match = re.search(re.escape(marker) + r"\s*(\[.*?\])", readme, re.S)
        if not match or ast.literal_eval(match[1]) != names:
            raise ValueError("로컬 KOTE README의 레이블 순서를 확인할 수 없습니다.")


def read_splits(root: Path, names: list[str]) -> dict[str, Split]:
    splits, seen_ids, exact, normalized = {}, set(), {}, {}
    for split in SPLITS:
        texts, labels, keep = [], [], []
        seen, keys, counts = set(), set(), Counter()
        with (root / f"{split}.tsv").open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter="\t", strict=True)
            for row in reader:
                error = f"{split}.tsv {reader.line_num}행의 ID, 문장 또는 레이블을 확인하세요."
                if (len(row) != 3 or not row[0].isdecimal() or not row[1].strip()
                        or not re.fullmatch(r"[0-9]+(?:,[0-9]+)*", row[2])):
                    raise ValueError(error)
                uid, text, ids = int(row[0]), row[1], list(map(int, row[2].split(",")))
                if uid in seen_ids or len(ids) != len(set(ids)) or max(ids) >= len(names):
                    raise ValueError(error)
                seen_ids.add(uid)
                key = " ".join(text.split())
                # 원본 순서를 유지한다. 학습 행은 모두 쓰고 중복 평가 행만 별도 표시한다.
                if split == "train" or (key not in keys and all(key not in s for s in normalized.values())):
                    keep.append(len(texts))
                texts.append(text)
                labels.append(ids)
                seen.add(text)
                keys.add(key)
                counts.update(ids)
        if not texts or set(counts) != set(range(len(names))):
            raise ValueError(f"{split}.tsv의 감정 ID 범위와 분포를 확인하세요.")
        stats = {
            "rows": len(texts), "evaluation_rows": len(keep), "missing": 0,
            "duplicates_exact": len(texts) - len(seen), "duplicates_whitespace": len(texts) - len(keys),
            "overlap_exact": {s: len(v & seen) for s, v in exact.items()},
            "overlap_whitespace": {s: len(v & keys) for s, v in normalized.items()},
            "support": {name: counts[i] for i, name in enumerate(names)},
            "total_labels": sum(counts.values()),
            "none_with_others": sum(24 in row and len(row) > 1 for row in labels),
        }
        splits[split] = Split(texts, labels, keep, stats)
        exact[split], normalized[split] = seen, keys
    return splits
