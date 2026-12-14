"""Evaluate only the pre-labelled fixtures. No user data or output files."""
import argparse
import json
import statistics
from time import perf_counter

from backend.config import ROOT_DIR
from backend.services.language_analysis import analyze_text


def rows(name):
    path = ROOT_DIR / "tests" / "fixtures" / f"topic_{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["dev", "eval"])
    split = parser.parse_args().split
    samples = rows(split)
    topics = json.loads((ROOT_DIR / "data/topics/topics.json").read_text(encoding="utf-8"))
    all_texts = [s for t in topics for s in t["examples"]]
    all_texts += [r["text"] for name in ["dev", "eval"] for r in rows(name)]
    assert len(set(all_texts)) == len(all_texts), "duplicate sentence"
    start = perf_counter()
    if not analyze_text("처음 연결").modules["embeddings"]:
        raise SystemExit("E5 unavailable")
    print(f"cold {(perf_counter()-start)*1000:.1f} ms")
    durations = []
    top1 = top3 = hold = correct = null_hold = 0
    for row in samples:
        label = row["label"]
        start = perf_counter()
        data = analyze_text(row["text"])
        durations.append((perf_counter()-start)*1000)
        result = data.topic_classification
        names = [t.name for t in result.top3]
        if label:
            top1 += names[0] == label
            top3 += label in names
            hold += not result.primary
            correct += result.primary == label
        else:
            null_hold += not result.primary
        a, b = result.top3[:2]
        rec = data.test_recommendation
        print(row["text"], label or "-", result.primary or "보류", "/".join(names),
              f"{a.cosine:.4f}", f"{a.cosine-b.cosine:.4f}", rec.title or "-", round(rec.score or 0, 3),
              "*" if label and label not in names else "")
    print("n, top1, top3, hold, correct, null_hold", sum(bool(r["label"]) for r in samples),
          top1, top3, hold, correct, null_hold)
    print("warm mean/median/p95 ms", statistics.mean(durations), statistics.median(durations),
          statistics.quantiles(durations, n=100, method="inclusive")[94])


if __name__ == "__main__":
    main()
