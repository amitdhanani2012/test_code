# churn-stream

A small streaming service that scores customers for churn risk.

## The scenario

A data scientist trained a churn model with [River](https://riverml.xyz)'s Adaptive Random Forest, a streaming variant of a random forest. They handed over:

- a frozen checkpoint, `model/arf_v1.pkl`, with its metadata in `model/arf_v1.meta.json`
- the code that trained it, `scripts/train.py`, and the history it was trained on, `data/history.jsonl`
- a sample of live events, `data/sample_events.jsonl`, and the scores they expect for it, `data/reference_scores.jsonl`

`src/churn_stream/` is the consumer that serves the model. It reads customer events from a JSONL file standing in for a Kafka topic, scores each one and writes the results. Producers and their payloads are described in `docs/event_schema.md`.

## Your tasks

1. **Stream scores don't match the data scientist's reference. Find out why and fix it.** Add a regression test for each fix: it should fail on the code as you found it and pass after your change.
2. **Make the consumer robust to bad events.** Live producers sometimes send bad events. The consumer must never crash, and must never silently score bad data. Events it can't score go to the dead-letter file with a reason.

Think aloud, ask questions at any time, and use whatever tools you normally use.

## Where to run commands

Unzipping gives you a folder called `churn-stream/`, the one containing this README. **Run every command below from inside `churn-stream/`** unless a step says otherwise:

```bash
cd path/to/churn-stream
```

The commands are the same on macOS, Linux and Windows. Where a shell needs something different, both versions are shown.

## 1. Setup (once, at the start)

From `churn-stream/`:

```bash
uv sync
```

Then record the starting point with git. Run these one line at a time; they work in every shell, including Windows PowerShell:

```bash
git init
git add -A
git commit -m "Starting point"
git tag start
```

Commit as you go if you like. `start` marks the code as you received it.

## 2. Running the consumer

From `churn-stream/`:

```bash
mkdir out
uv run consume --input data/sample_events.jsonl --output out/scores.jsonl --dead-letter out/dead_letter.jsonl
```

`mkdir out` is only needed once; `out/` is git-ignored. Scores go to `out/scores.jsonl` and rejected events to `out/dead_letter.jsonl`.

## Contract (do not change)

- **Command:** `uv run consume --input <events.jsonl> --output <scores.jsonl> --dead-letter <dead_letter.jsonl>`
- **Score line:** `{"event_id": "...", "churn_probability": <float between 0 and 1>}`, the probability that the customer churns
- **Dead-letter line:** `{"event_id": "..." or null, "reason": "<short code>"}`
- **Exit code:** 0 when the run completes, even if some events were rejected

Everything else can change: restructure the code, add modules, add tests.

## 3. Tests

From `churn-stream/`:

```bash
uv run pytest tests/eval -v     # the evaluation tests
uv run pytest -v                # everything: the evaluation tests and your own
```

`tests/eval/` holds the evaluation tests; `tests/eval/conftest.py` runs the `consume` command exactly as above and must not be edited. Put your own tests in `tests/`, outside `tests/eval/` (for example `tests/test_scoring.py`).

## 4. At the end of the session

The interviewer will tell you when. Run these from `churn-stream/`, in this order.

**a. Commit your work and create the patch file:**

```bash
git add -A
git commit -m "Final"
git diff start --output=changes.patch
```

**b. Add the extra test file.** The interviewer shares a zip containing one `.py` file. Unzip it into `tests/eval/`:

```bash
unzip path/to/the.zip -d tests/eval                                       # macOS / Linux
Expand-Archive path\to\the.zip -DestinationPath tests\eval              # Windows PowerShell
```

**c. Run the evaluation tests and save the output:**

```bash
uv run pytest tests/eval -v | tee test_output.txt                         # macOS / Linux
uv run pytest tests/eval -v | Tee-Object -FilePath test_output.txt        # Windows PowerShell
```

**d. Send the interviewer** `changes.patch` and `test_output.txt`, both in `churn-stream/`.
