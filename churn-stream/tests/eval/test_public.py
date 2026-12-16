"""Evaluation tests you can run at any time: uv run pytest tests/eval -v"""

from __future__ import annotations

import json


def test_sample_stream_exits_cleanly(run_consumer, sample_lines):
    result = run_consumer(sample_lines)
    assert result.exit_code == 0, result.stderr


def test_score_lines_have_the_documented_shape(run_consumer, sample_lines):
    result = run_consumer(sample_lines)
    assert len(result.scores) == len(sample_lines)
    for line in result.scores:
        assert set(line) == {"event_id", "churn_probability"}
        probability = line["churn_probability"]
        assert isinstance(probability, (int, float)) and not isinstance(probability, bool)
        assert 0.0 <= probability <= 1.0


def test_event_missing_a_field_is_dead_lettered(run_consumer, sample_lines):
    event = json.loads(sample_lines[0])
    del event["tenure_months"]
    result = run_consumer([event])
    assert result.exit_code == 0, result.stderr
    assert result.scores == []
    assert [row["event_id"] for row in result.dead_letters] == [event["event_id"]]
    assert result.dead_letters[0]["reason"]
