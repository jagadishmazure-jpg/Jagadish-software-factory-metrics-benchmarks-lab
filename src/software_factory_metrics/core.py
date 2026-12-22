"""Core logic: factory metrics, benchmark runs, success criteria, gaming.

Deterministic and offline. Metrics describe flow (lead time, throughput),
quality (escaped defects, rework) and cost. A benchmark is a fixed set of
representative tasks run the same way every time. Success criteria are
written before the run. Gaming detection rejects results where the headline
number improved by harming a guardrail or by shrinking the sample.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class PeriodMetrics:
    label: str
    changes_landed: int
    lead_time_hours: tuple      # per change, idea -> landed
    escaped_defects: int
    rework_changes: int         # landed changes later reverted/fixed
    agent_runs: int
    human_review_hours: float
    cost_units: float

def _median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

def compute_metrics(p):
    if p.changes_landed <= 0:
        raise ValueError("changes_landed must be positive")
    if len(p.lead_time_hours) != p.changes_landed:
        raise ValueError("one lead time per landed change required")
    if min(p.escaped_defects, p.rework_changes, p.agent_runs) < 0:
        raise ValueError("counts must be >= 0")
    if p.human_review_hours < 0 or p.cost_units < 0:
        raise ValueError("hours and cost must be >= 0")
    return {
        "label": p.label,
        "throughput": p.changes_landed,
        "median_lead_time_hours": round(_median(p.lead_time_hours), 2),
        "escaped_defect_rate": round(p.escaped_defects / p.changes_landed, 4),
        "rework_rate": round(p.rework_changes / p.changes_landed, 4),
        "runs_per_change": round(p.agent_runs / p.changes_landed, 2),
        "review_hours_per_change": round(p.human_review_hours / p.changes_landed, 2),
        "cost_per_change": round(p.cost_units / p.changes_landed, 2),
    }

@dataclass(frozen=True)
class BenchmarkCase:
    case_id: str
    task: str
    difficulty: str            # "easy" | "medium" | "hard"
    passed: bool
    minutes: float
    cost_units: float

def run_benchmark(cases, min_cases=10):
    if len(cases) < min_cases:
        raise ValueError(f"benchmark needs at least {min_cases} cases, got {len(cases)}")
    ids = [c.case_id for c in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate benchmark case_id")
    for c in cases:
        if c.difficulty not in ("easy", "medium", "hard"):
            raise ValueError(f"bad difficulty: {c.difficulty}")
    by_diff = {}
    for d in ("easy", "medium", "hard"):
        subset = [c for c in cases if c.difficulty == d]
        if subset:
            by_diff[d] = round(sum(c.passed for c in subset) / len(subset), 4)
    return {
        "cases": len(cases),
        "pass_rate": round(sum(c.passed for c in cases) / len(cases), 4),
        "pass_rate_by_difficulty": by_diff,
        "median_minutes": round(_median([c.minutes for c in cases]), 2),
        "total_cost_units": round(sum(c.cost_units for c in cases), 2),
    }

@dataclass(frozen=True)
class SuccessCriteria:
    """Written BEFORE measuring. All must hold; no cherry-picking after."""
    min_pass_rate: float
    max_escaped_defect_rate: float
    max_median_lead_time_hours: float
    max_cost_per_change: float

def evaluate_success(criteria, benchmark, metrics):
    checks = {
        "pass_rate": benchmark["pass_rate"] >= criteria.min_pass_rate,
        "escaped_defects": metrics["escaped_defect_rate"] <= criteria.max_escaped_defect_rate,
        "lead_time": metrics["median_lead_time_hours"] <= criteria.max_median_lead_time_hours,
        "cost": metrics["cost_per_change"] <= criteria.max_cost_per_change,
    }
    return all(checks.values()), checks

def detect_gaming(before, after, headline="throughput"):
    """Reject headline gains bought by harming guardrails or shrinking scope.

    before/after are compute_metrics dicts. Returns (gaming, reasons).
    """
    reasons = []
    if headline == "throughput":
        improved = after[headline] > before[headline]
    else:
        improved = after[headline] < before[headline]
    if not improved:
        return False, ["headline did not improve; nothing to explain"]
    if after["escaped_defect_rate"] > before["escaped_defect_rate"]:
        reasons.append("escaped defect rate worsened while headline improved")
    if after["rework_rate"] > before["rework_rate"]:
        reasons.append("rework rate worsened while headline improved")
    if headline != "throughput" and after["throughput"] < 0.5 * before["throughput"]:
        reasons.append("sample shrank by more than half; comparison invalid")
    return bool(reasons), reasons
