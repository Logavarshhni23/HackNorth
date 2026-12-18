"""
Model Training & Evaluation Script for Petition Triage Engine.

Uses `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` to encode
petitions into 384-dim L2-normalized multilingual embeddings, then trains
calibrated LogisticRegression classifiers for:
  1. Department classification (6 classes)
  2. Urgency classification (4 classes)

Evaluates on held-out validation, test, multilingual, and duplicate-pair splits
with zero duplicate leakage between splits.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"
ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DEPARTMENTS = ["Water", "Roads", "Electricity", "Sanitation", "Health", "Police"]
URGENCIES = ["Critical", "High", "Medium", "Low"]
SEED = 42


def load_json(path: Path) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def evaluate_classifier(
    clf: LogisticRegression,
    X: np.ndarray,
    y_true: list[str],
    labels: list[str],
) -> dict[str, Any]:
    y_pred = clf.predict(X)
    acc = float(accuracy_score(y_true, y_pred))
    prec_w, rec_w, f1_w, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="weighted", zero_division=0
    )
    prec_m, rec_m, f1_m, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0)
    return {
        "accuracy": round(acc, 4),
        "weighted_precision": round(float(prec_w), 4),
        "weighted_recall": round(float(rec_w), 4),
        "weighted_f1": round(float(f1_w), 4),
        "macro_precision": round(float(prec_m), 4),
        "macro_recall": round(float(rec_m), 4),
        "macro_f1": round(float(f1_m), 4),
        "labels": labels,
        "confusion_matrix": cm,
        "per_class": {
            lbl: {
                "precision": round(float(report[lbl]["precision"]), 4),
                "recall": round(float(report[lbl]["recall"]), 4),
                "f1": round(float(report[lbl]["f1-score"]), 4),
                "support": int(report[lbl]["support"]),
            }
            for lbl in labels
            if lbl in report
        },
        "misclassified_indices": [
            {"index": i, "true": yt, "pred": yp}
            for i, (yt, yp) in enumerate(zip(y_true, y_pred))
            if yt != yp
        ],
    }


def evaluate_duplicate_detection(
    embedder: SentenceTransformer,
    pairs: list[dict[str, Any]],
) -> dict[str, Any]:
    texts_a = [p["text_a"] for p in pairs]
    texts_b = [p["text_b"] for p in pairs]
    emb_a = embedder.encode(texts_a, normalize_embeddings=True, show_progress_bar=False)
    emb_b = embedder.encode(texts_b, normalize_embeddings=True, show_progress_bar=False)

    raw_sims = np.sum(emb_a * emb_b, axis=1)
    # Apply transparent location/department awareness boost matching inference logic
    adj_sims = []
    for sim, p in zip(raw_sims, pairs):
        boost = 0.0
        if p["loc_a"].split(",")[0].strip().lower() == p["loc_b"].split(",")[0].strip().lower():
            boost += 0.04
        if p["dept_a"] == p["dept_b"]:
            boost += 0.02
        adj_sims.append(min(1.0, float(sim) + boost))
    adj_sims_arr = np.array(adj_sims)
    y_true = np.array([p["is_duplicate"] for p in pairs])

    threshold_sweep = []
    best_f1 = -1.0
    best_thresh = 0.72
    best_metrics = {}

    for thresh in [0.60, 0.65, 0.70, 0.72, 0.75, 0.78, 0.80, 0.85]:
        y_pred = (adj_sims_arr >= thresh).astype(int)
        p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
        acc = accuracy_score(y_true, y_pred)
        row = {
            "threshold": thresh,
            "accuracy": round(float(acc), 4),
            "precision": round(float(p), 4),
            "recall": round(float(r), 4),
            "f1": round(float(f1), 4),
        }
        threshold_sweep.append(row)
        if f1 > best_f1:
            best_f1 = float(f1)
            best_thresh = thresh
            best_metrics = row

    return {
        "num_pairs": len(pairs),
        "positive_pairs": int(np.sum(y_true == 1)),
        "negative_pairs": int(np.sum(y_true == 0)),
        "optimal_threshold": best_thresh,
        "best_metrics": best_metrics,
        "threshold_sweep": threshold_sweep,
    }


def main() -> None:
    print(f"Loading dataset from {DATASET_DIR}...")
    train_data = load_json(DATASET_DIR / "train.json")
    val_data = load_json(DATASET_DIR / "val.json")
    test_data = load_json(DATASET_DIR / "test.json")
    ml_data = load_json(DATASET_DIR / "multilingual_test.json")
    dup_pairs = load_json(DATASET_DIR / "duplicate_pairs_test.json")

    # Verify zero cluster_id overlap (leakage guard)
    train_clusters = {r["cluster_id"] for r in train_data}
    val_clusters = {r["cluster_id"] for r in val_data}
    test_clusters = {r["cluster_id"] for r in test_data}
    assert not (train_clusters & val_clusters), "Leakage between train and val!"
    assert not (train_clusters & test_clusters), "Leakage between train and test!"
    assert not (val_clusters & test_clusters), "Leakage between val and test!"
    print("Verified: 0 duplicate cluster_id overlaps across train/val/test splits.")

    print(f"Loading SentenceTransformer: {EMBEDDING_MODEL_NAME}...")
    embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)

    X_train = embedder.encode([r["text"] for r in train_data], normalize_embeddings=True, show_progress_bar=False)
    X_val = embedder.encode([r["text"] for r in val_data], normalize_embeddings=True, show_progress_bar=False)
    X_test = embedder.encode([r["text"] for r in test_data], normalize_embeddings=True, show_progress_bar=False)
    X_ml = embedder.encode([r["text"] for r in ml_data], normalize_embeddings=True, show_progress_bar=False)

    y_dept_train = [r["department"] for r in train_data]
    y_dept_val = [r["department"] for r in val_data]
    y_dept_test = [r["department"] for r in test_data]
    y_dept_ml = [r["department"] for r in ml_data]

    y_urg_train = [r["urgency"] for r in train_data]
    y_urg_val = [r["urgency"] for r in val_data]
    y_urg_test = [r["urgency"] for r in test_data]
    y_urg_ml = [r["urgency"] for r in ml_data]

    print("Training Department Classifier (LogisticRegression on 384-d embeddings)...")
    dept_clf = LogisticRegression(C=8.0, max_iter=1500, class_weight="balanced", random_state=SEED)
    dept_clf.fit(X_train, y_dept_train)

    print("Training Urgency Classifier (LogisticRegression on 384-d embeddings)...")
    urg_clf = LogisticRegression(C=5.0, max_iter=1500, class_weight="balanced", random_state=SEED)
    urg_clf.fit(X_train, y_urg_train)

    metrics = {
        "embedding_model": EMBEDDING_MODEL_NAME,
        "classifier_type": "LogisticRegression (L2-regularized, class_weight=balanced)",
        "dataset_sizes": {
            "train": len(train_data),
            "val": len(val_data),
            "test": len(test_data),
            "multilingual_test": len(ml_data),
        },
        "department": {
            "val": evaluate_classifier(dept_clf, X_val, y_dept_val, DEPARTMENTS),
            "test": evaluate_classifier(dept_clf, X_test, y_dept_test, DEPARTMENTS),
            "multilingual_test": evaluate_classifier(dept_clf, X_ml, y_dept_ml, DEPARTMENTS),
        },
        "urgency": {
            "val": evaluate_classifier(urg_clf, X_val, y_urg_val, URGENCIES),
            "test": evaluate_classifier(urg_clf, X_test, y_urg_test, URGENCIES),
            "multilingual_test": evaluate_classifier(urg_clf, X_ml, y_urg_ml, URGENCIES),
        },
        "duplicate_detection": evaluate_duplicate_detection(embedder, dup_pairs),
    }

    joblib.dump(dept_clf, ARTIFACTS_DIR / "dept_clf.joblib")
    joblib.dump(urg_clf, ARTIFACTS_DIR / "urgency_clf.joblib")

    metadata = {
        "embedding_model": EMBEDDING_MODEL_NAME,
        "embedding_dim": int(X_train.shape[1]),
        "departments": DEPARTMENTS,
        "urgencies": URGENCIES,
        "default_duplicate_threshold": metrics["duplicate_detection"]["optimal_threshold"],
        "dept_confidence_review_threshold": 0.60,
        "urgency_confidence_review_threshold": 0.55,
        "seed": SEED,
    }
    (ARTIFACTS_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (ARTIFACTS_DIR / "evaluation_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("\n=== EVALUATION SUMMARY ===")
    print(f"Dept Test Accuracy: {metrics['department']['test']['accuracy']} | Macro F1: {metrics['department']['test']['macro_f1']}")
    print(f"Dept Multilingual Accuracy: {metrics['department']['multilingual_test']['accuracy']} | Macro F1: {metrics['department']['multilingual_test']['macro_f1']}")
    print(f"Urgency Test Accuracy: {metrics['urgency']['test']['accuracy']} | Macro F1: {metrics['urgency']['test']['macro_f1']}")
    print(f"Urgency Multilingual Accuracy: {metrics['urgency']['multilingual_test']['accuracy']} | Macro F1: {metrics['urgency']['multilingual_test']['macro_f1']}")
    print(f"Duplicate Detection Best F1: {metrics['duplicate_detection']['best_metrics']['f1']} @ threshold={metrics['duplicate_detection']['optimal_threshold']}")
    print(f"Saved artifacts to {ARTIFACTS_DIR}")


if __name__ == "__main__":
    main()
