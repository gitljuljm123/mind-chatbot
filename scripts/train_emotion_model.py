"""프로젝트 루트에서 python -m scripts.train_emotion_model 로 한 번 실행한다."""

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

# 수치 라이브러리 초기화 전에 이 학습 프로세스의 병렬도를 제한한다.
for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import hamming_loss, precision_recall_fscore_support
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.svm import LinearSVC

from backend.config import KOTE_DIR, MODEL_PATH, MODEL_RECEIPT, REPORTS_DIR
from backend.nlp.emotion_features import (
    PREPROCESSING, emotion_features, group_mapping, label_names, runtime_versions,
)
from backend.nlp.morphology import analyzer
from scripts.kote import check_readme, read_splits

TFIDF = dict(ngram_range=(1, 2), min_df=2, max_features=80000, sublinear_tf=True,
             lowercase=False, token_pattern=None, norm="l2")
SVM = dict(C=1.0, class_weight="balanced", dual=True, max_iter=3000,
           random_state=42, loss="squared_hinge")


def write_json(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def evaluate(split, gold, predicted, names, writer=None):
    metrics = precision_recall_fscore_support(gold, predicted, average=None, zero_division=0)
    if writer is not None:
        for i, (name, (p, r, f1, support)) in enumerate(zip(names, zip(*metrics))):
            writer.writerow([split, i, name, p, r, f1, int(support)])
    p, r, f1, _ = precision_recall_fscore_support(gold, predicted, average="micro", zero_division=0)
    return {
        "rows": gold.shape[0], "micro_precision": float(p), "micro_recall": float(r),
        "micro_f1": float(f1), "macro_f1": float(metrics[2].mean()),
        "hamming_loss": float(hamming_loss(gold, predicted)),
    }


def evaluate_service(split, gold, predicted, features, names):
    """모델 자체 평가와 별개로 영벡터 보류까지 반영한 서비스 출력을 측정한다."""
    x = features.tocsr()
    has_features = x.indptr[1:] != x.indptr[:-1]
    masked = predicted.multiply(has_features[:, None]).tocsr()
    masked.eliminate_zeros()
    return {
        **evaluate(split, gold, masked, names),
        "no_features": int((~has_features).sum()),
        "abstained": int((masked.indptr[1:] == masked.indptr[:-1]).sum()),
    }


def train():
    start = perf_counter()
    names = label_names()
    check_readme(KOTE_DIR, names)
    group_mapping(names)
    splits = read_splits(KOTE_DIR, names)
    metadata = {
        "model": "kote-linear-svc-v1", "created_utc": datetime.now(timezone.utc).isoformat(),
        "versions": runtime_versions(), "labels": names, "preprocessing": PREPROCESSING,
        "vectorizer": {**TFIDF, "tokenizer": "str.split"}, "linear_svc": SVM,
        "train_rows": len(splits["train"].texts),
    }
    print("KOTE", {s: (len(d.texts), len(d.clean_indices)) for s, d in splits.items()}, flush=True)
    timings, docs = {}, {}
    t = perf_counter()
    for split, data in splits.items():
        docs[split] = []
        for i, text in enumerate(data.texts, 1):
            docs[split].append(emotion_features(analyzer.tokenize(text)))
            if i % 5000 == 0:
                print("Kiwi", split, i, flush=True)
    timings["kiwi"] = perf_counter() - t
    t = perf_counter()
    vectorizer = TfidfVectorizer(tokenizer=str.split, **TFIDF)
    encoder = MultiLabelBinarizer(classes=range(len(names)), sparse_output=True)
    x = vectorizer.fit_transform(docs.pop("train"))
    y = encoder.fit_transform(splits["train"].labels)
    metadata["features"] = x.shape[1]
    timings["vectorizer_encoder_fit"] = perf_counter() - t
    print("Fitting OneVsRestClassifier", x.shape, x.nnz, flush=True)
    t = perf_counter()
    classifier = OneVsRestClassifier(LinearSVC(**SVM), n_jobs=1).fit(x, y)
    timings["svm_fit"] = perf_counter() - t
    del x, y
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    results, service = {}, {}
    with (REPORTS_DIR / "emotion_classification_report.csv").open(
            "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["split", "id", "label", "precision", "recall", "f1", "support"])
        for split in ("val", "test"):
            t = perf_counter()
            data = splits[split]
            features = vectorizer.transform(docs.pop(split))
            gold = encoder.transform(data.labels)
            predicted = classifier.predict(features)
            timings[split + "_transform_predict"] = perf_counter() - t
            keep = data.clean_indices
            results[split] = evaluate(split, gold[keep], predicted[keep], names, writer)
            service[split] = evaluate_service(split, gold[keep], predicted[keep], features[keep], names)
            if len(keep) != len(data.texts):
                results[split + "_full"] = evaluate(split + "_full", gold, predicted, names, writer)
            print(split, results[split], flush=True)

    # 신뢰 기준은 모델 파일과 다른 로컬 경로에 학습 프로세스만 기록한다.
    MODEL_PATH.parent.mkdir(exist_ok=True)
    temp = MODEL_PATH.with_suffix(".pending.joblib")
    joblib.dump({"vectorizer": vectorizer, "classifier": classifier, "encoder": encoder,
                 "metadata": metadata}, temp, compress=3)
    digest = hashlib.sha256(temp.read_bytes()).hexdigest()
    temp.replace(MODEL_PATH)
    write_json(MODEL_RECEIPT, {"sha256": digest, "versions": metadata["versions"]})
    timings["total"] = perf_counter() - start
    report = {
        "metadata": metadata, "dataset": {s: d.stats for s, d in splits.items()},
        "evaluation": results, "service_evaluation": service,
        "seconds": timings, "model_bytes": MODEL_PATH.stat().st_size,
        "sha256": digest,
    }
    write_json(REPORTS_DIR / "emotion_metrics.json", report)
    print("Saved", MODEL_PATH.name, report["model_bytes"], "bytes", timings, flush=True)


if __name__ == "__main__":
    train()
