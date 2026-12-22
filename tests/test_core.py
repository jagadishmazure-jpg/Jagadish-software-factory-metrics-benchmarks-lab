import pytest
from software_factory_metrics import (PeriodMetrics, compute_metrics, BenchmarkCase,
                    run_benchmark, SuccessCriteria, evaluate_success,
                    detect_gaming)

def _period(**kw):
    base = dict(label="p", changes_landed=4, lead_time_hours=(10, 20, 30, 40),
                escaped_defects=1, rework_changes=1, agent_runs=8,
                human_review_hours=4.0, cost_units=200)
    base.update(kw); return PeriodMetrics(**base)

def test_metrics_values():
    m = compute_metrics(_period())
    assert m["throughput"] == 4 and m["median_lead_time_hours"] == 25.0
    assert m["escaped_defect_rate"] == 0.25 and m["cost_per_change"] == 50.0
    assert m["runs_per_change"] == 2.0

def test_metrics_validation():
    with pytest.raises(ValueError): compute_metrics(_period(changes_landed=0))
    with pytest.raises(ValueError): compute_metrics(_period(lead_time_hours=(1, 2)))
    with pytest.raises(ValueError): compute_metrics(_period(escaped_defects=-1))
    with pytest.raises(ValueError): compute_metrics(_period(cost_units=-5))

def _cases(n=12, passes=9):
    return [BenchmarkCase(f"C{i}", "t", ["easy", "medium", "hard"][i % 3],
                          i < passes, 5 + i, 10.0) for i in range(n)]

def test_benchmark_pass_rate_and_split():
    b = run_benchmark(_cases())
    assert b["cases"] == 12 and b["pass_rate"] == 0.75
    assert set(b["pass_rate_by_difficulty"]) == {"easy", "medium", "hard"}

def test_benchmark_too_small_rejected():
    with pytest.raises(ValueError): run_benchmark(_cases(5, 5))

def test_benchmark_duplicate_ids_rejected():
    cases = _cases(); cases[1] = BenchmarkCase("C0", "t", "easy", True, 5, 10)
    with pytest.raises(ValueError): run_benchmark(cases)

def test_benchmark_bad_difficulty_rejected():
    cases = _cases(); cases[0] = BenchmarkCase("X", "t", "trivial", True, 5, 10)
    with pytest.raises(ValueError): run_benchmark(cases)

def _metrics(**kw):
    base = dict(label="p", changes_landed=10, lead_time_hours=tuple([20]*10),
                escaped_defects=0, rework_changes=0, agent_runs=20,
                human_review_hours=5.0, cost_units=500)
    base.update(kw); return compute_metrics(PeriodMetrics(**base))

def test_success_all_criteria():
    ok, checks = evaluate_success(SuccessCriteria(0.7, 0.05, 24, 60),
                                  run_benchmark(_cases()), _metrics())
    assert ok and all(checks.values())

def test_success_fails_on_one_criterion():
    ok, checks = evaluate_success(SuccessCriteria(0.7, 0.05, 24, 40),
                                  run_benchmark(_cases()), _metrics())
    assert not ok and checks["cost"] is False and checks["pass_rate"] is True

def test_gaming_defects_flagged():
    gamed = _metrics(changes_landed=40, lead_time_hours=tuple([3]*40),
                     escaped_defects=8)
    gaming, reasons = detect_gaming(_metrics(), gamed)
    assert gaming and any("defect" in r for r in reasons)

def test_gaming_rework_flagged():
    gamed = _metrics(changes_landed=20, lead_time_hours=tuple([9]*20),
                     rework_changes=6)
    gaming, reasons = detect_gaming(_metrics(), gamed)
    assert gaming and any("rework" in r for r in reasons)

def test_honest_improvement_not_flagged():
    after = _metrics(changes_landed=14, lead_time_hours=tuple([15]*14))
    gaming, _ = detect_gaming(_metrics(), after)
    assert not gaming

def test_no_improvement_no_gaming():
    gaming, reasons = detect_gaming(_metrics(), _metrics())
    assert not gaming and reasons

def test_shrunk_sample_flagged():
    before = _metrics(changes_landed=40, lead_time_hours=tuple([20]*40))
    after = _metrics(changes_landed=10, lead_time_hours=tuple([5]*10))
    gaming, reasons = detect_gaming(before, after,
                                    headline="median_lead_time_hours")
    assert gaming and any("shrank" in r for r in reasons)

def test_median_odd_count():
    m = compute_metrics(_period(changes_landed=3, lead_time_hours=(5, 9, 7)))
    assert m["median_lead_time_hours"] == 7

def test_benchmark_cost_and_minutes():
    b = run_benchmark(_cases())
    assert b["total_cost_units"] == 120.0 and b["median_minutes"] == 10.5

def test_review_hours_per_change():
    assert _metrics()["review_hours_per_change"] == 0.5

def test_success_boundary_values_pass():
    ok, _ = evaluate_success(SuccessCriteria(0.75, 0.0, 20, 50),
                             run_benchmark(_cases()), _metrics())
    assert ok

def test_gaming_both_guardrails_listed():
    gamed = _metrics(changes_landed=30, lead_time_hours=tuple([4]*30),
                     escaped_defects=6, rework_changes=9)
    gaming, reasons = detect_gaming(_metrics(), gamed)
    assert gaming and len(reasons) == 2
