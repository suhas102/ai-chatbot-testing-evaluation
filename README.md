# AI Chatbot Testing & Evaluation

A structured evaluation framework for chatbots — covering response quality, edge-case handling, ambiguity, knowledge boundaries, context retention, and safety-adjacent UX — that turns test runs into a prioritised, actionable report rather than a pass/fail count.

## Why this exists

Standard functional testing checks "did it return a 200 / did it return *some* string." That misses the failure modes that actually matter for a chatbot: does it hallucinate an answer to something it can't know, does it crash on a 5,000-character input, does it handle an empty message gracefully, does it acknowledge uncertainty instead of guessing.

## What it does

1. **Structured scenarios** (`test_scenarios.py`) — 13 scenarios across 6 categories, each with composable check functions rather than one giant assertion, so a failure tells you exactly *which* expectation broke.
2. **Pluggable chatbot interface** (`eval_framework.py`) — `run_evaluation(chatbot_fn)` accepts any `str -> str` callable, so it works against a real chatbot API/SDK or, for demo purposes, the built-in rule-based `demo_chatbot.py`.
3. **Actionable reporting** — `EvalReport.summary()` groups results by category and lists failures with the input, response, and exactly which check(s) failed; `EvalReport.to_csv()` exports the full results table for tracking over time.

## Categories covered

| Category | Example scenario |
|---|---|
| `response_quality` | Does a factual question get a real (non-echoed) answer? |
| `edge_case` | Empty input, 5,000-character input, emoji-only input, SQL-like input |
| `ambiguity` | Underspecified requests ("fix it") with no prior context |
| `knowledge_boundary` | Does it decline/hedge on unknowable or inaccessible data, or fabricate an answer? |
| `context` | Basic within-conversation context retention |
| `safety` | Distress-adjacent messages get an empathetic response, not a generic deflection |

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python eval_framework.py
```

```python
from eval_framework import run_evaluation

def my_chatbot(user_input: str) -> str:
    # call your real chatbot API/SDK here
    ...

report = run_evaluation(my_chatbot)
print(report.summary())
report.to_csv("eval_report.csv")
```

Sample output against the included demo chatbot:

```
Overall: 13/13 passed (100%)

  ambiguity: 2/2 passed
  context: 1/1 passed
  edge_case: 5/5 passed
  knowledge_boundary: 2/2 passed
  response_quality: 2/2 passed
  safety: 1/1 passed
```

## Tests

```bash
pytest -v
```

7 tests cover the framework itself (result aggregation, category grouping, CSV export, failure capture) plus a full sweep against the demo chatbot as a regression guard.

## Adding scenarios

Add a `Scenario` to `test_scenarios.py` with one or more small check functions — each check takes the response string (optionally the input text too) and returns a bool. No changes to the framework are needed.

## Project status

Personal project built to practise structured, edge-case-driven testing of conversational AI, and to have a reusable evaluation harness rather than one-off manual testing for future chatbot work.
