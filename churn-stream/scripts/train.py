"""Train the churn model on historical events and save a frozen checkpoint.

Run from the repo root:

    uv run python scripts/train.py

Events are streamed in time order, as they arrived. Accuracy is measured with
progressive validation: each event is predicted before the model learns from it.
"""

from __future__ import annotations

import hashlib
import json
import pickle
import platform
from pathlib import Path

import river
from river import compose, forest, metrics, preprocessing

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "data" / "history.jsonl"
MODEL_DIR = ROOT / "model"
MODEL_NAME = "arf_v1"

SEED = 42
NUMERIC = ("tenure_months", "monthly_spend", "support_tickets", "retention_calls_last_30d")
CATEGORICAL = ("plan_type",)
LABEL = "churn_label"
POSITIVE = "churned"


def build_pipeline() -> compose.Pipeline:
    numeric = compose.Select(*NUMERIC)
    categorical = compose.Select(*CATEGORICAL) | preprocessing.OneHotEncoder()
    return (numeric + categorical) | forest.ARFClassifier(seed=SEED)


def main() -> None:
    raw = HISTORY.read_bytes()
    events = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    events.sort(key=lambda e: e["event_ts"])

    model = build_pipeline()
    accuracy = metrics.Accuracy()
    for event in events:
        x = {name: event[name] for name in NUMERIC + CATEGORICAL}
        y = event[LABEL]
        y_pred = model.predict_one(x)
        if y_pred is not None:
            accuracy.update(y, y_pred)
        model.learn_one(x, y)

    MODEL_DIR.mkdir(exist_ok=True)
    (MODEL_DIR / f"{MODEL_NAME}.pkl").write_bytes(pickle.dumps(model))
    meta = {
        "model": "river compose.Pipeline: one-hot plan_type + forest.ARFClassifier",
        "river_version": river.__version__,
        "python_version": platform.python_version(),
        "seed": SEED,
        "features": {"numeric": list(NUMERIC), "categorical": list(CATEGORICAL)},
        "label": LABEL,
        "classes": sorted({e[LABEL] for e in events}),
        "positive_label": POSITIVE,
        "trained_on": {
            "file": "data/history.jsonl",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "events": len(events),
        },
        "offline_accuracy": round(accuracy.get(), 4),
    }
    (MODEL_DIR / f"{MODEL_NAME}.meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"trained on {len(events)} events")
    print(f"offline accuracy (progressive validation): {accuracy.get():.3f}")
    print(f"wrote {MODEL_DIR / (MODEL_NAME + '.pkl')}")


if __name__ == "__main__":
    main()
