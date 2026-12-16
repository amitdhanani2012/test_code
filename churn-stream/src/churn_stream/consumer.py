"""Score customer events from a JSONL stream with the churn model.

    uv run consume --input events.jsonl --output scores.jsonl --dead-letter dead_letter.jsonl

The input file stands in for a Kafka topic: one JSON event per line.
"""

from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path

from churn_stream.features import FEATURES, to_features

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MODEL = REPO_ROOT / "model" / "arf_v1.pkl"

REQUIRED_FIELDS = ("event_id", "customer_id", "event_ts", "schema_version", *FEATURES)


def load_model(path: Path):
    with open(path, "rb") as fh:
        return pickle.load(fh)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", required=True, type=Path, help="JSONL file of events")
    parser.add_argument("--output", required=True, type=Path, help="JSONL file for scores")
    parser.add_argument("--dead-letter", required=True, type=Path, help="JSONL file for rejected events")
    parser.add_argument("--model", default=DEFAULT_MODEL, type=Path, help="pickled model checkpoint")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    model = load_model(args.model)

    with (
        open(args.input, encoding="utf-8") as source,
        open(args.output, "w", encoding="utf-8") as scores,
        open(args.dead_letter, "w", encoding="utf-8") as dead_letters,
    ):
        for line in source:
            if not line.strip():
                continue
            event = json.loads(line)

            if any(field not in event for field in REQUIRED_FIELDS):
                dead_letters.write(json.dumps({"event_id": event.get("event_id"), "reason": "missing_field"}) + "\n")
                continue

            x = to_features(event)
            proba = model.predict_proba_one(x)
            score = float(proba.get("churn", 0.0))
            scores.write(json.dumps({"event_id": event["event_id"], "churn_probability": score}) + "\n")

            # Online learning keeps the model fresh between scheduled retrains.
            model.learn_one(x, max(proba, key=proba.get))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
