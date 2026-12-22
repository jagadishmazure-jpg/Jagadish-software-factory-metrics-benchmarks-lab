# Software Factory Metrics & Benchmarks Lab

By Aventure Cloud

## Recruiter summary

Balanced factory metrics (flow, quality, human effort, cost), a versioned benchmark simulator split by difficulty, pre-registered success criteria, and gaming detection that rejects headline gains bought with defects, rework, or a shrunken sample. Offline, deterministic, standard library only, fictional NorthHarvest data. 18 tests.

## Architecture

```mermaid
flowchart LR
  Period[Period run records] --> Metrics[Balanced metrics]
  Tasks[Fixed benchmark tasks] --> Bench[Pass rate by difficulty]
  Metrics --> Criteria[Success criteria written first]
  Bench --> Criteria
  Metrics --> Gaming[Gaming detector]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
before: {'label': 'before', 'throughput': 10, 'median_lead_time_hours': 31.5, 'escaped_defect_rate': 0.1, 'rework_rate': 0.2, 'runs_per_change': 4.6, 'review_hours_per_change': 2.5, 'cost_per_change': 90.0}
after:  {'label': 'after', 'throughput': 16, 'median_lead_time_hours': 13.0, 'escaped_defect_rate': 0.0, 'rework_rate': 0.0625, 'runs_per_change': 3.25, 'review_hours_per_change': 1.25, 'cost_per_change': 60.0}
gaming check: (False, [])
benchmark: {'cases': 15, 'pass_rate': 0.8, 'pass_rate_by_difficulty': {'easy': 0.8, 'medium': 0.8, 'hard': 0.8}, 'median_minutes': 15, 'total_cost_units': 180.0}
success: (True, {'pass_rate': True, 'escaped_defects': True, 'lead_time': True, 'cost': True})
gamed period: {'label': 'gamed', 'throughput': 30, 'median_lead_time_hours': 4.0, 'escaped_defect_rate': 0.2, 'rework_rate': 0.3, 'runs_per_change': 1.0, 'review_hours_per_change': 0.1, 'cost_per_change': 10.0}
gaming check (gamed): (True, ['escaped defect rate worsened while headline improved', 'rework rate worsened while headline improved'])
```

`python3 eval_gate.py`:

```text
PASS: median lead time computed
PASS: escaped defect rate computed
PASS: benchmark pass rate
PASS: too-small benchmark rejected (cherry-pick guard)
PASS: all success criteria met
PASS: throughput bought with defects flagged as gaming
PASS: honest improvement not flagged
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q
```

## Honest limits

Offline simulation with fictional data. No cloud resources, no network, no real repository or model calls. Deployment shapes in the companion document are shown, not run.
