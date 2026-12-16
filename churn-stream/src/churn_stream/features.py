"""Turn a customer event into the feature dict the model was trained on."""

from __future__ import annotations

FEATURES = (
    "tenure_months",
    "monthly_spend",
    "support_tickets",
    "retention_calls_last_30d",
    "plan_type",
)


def to_features(event: dict) -> dict:
    return {name: event[name] for name in FEATURES}
