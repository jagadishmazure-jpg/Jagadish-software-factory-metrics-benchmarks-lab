"""Eval gate: behaviour checks incl. reject/gaming cases. Exit 1 on fail."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from software_factory_metrics import (PeriodMetrics, compute_metrics, BenchmarkCase,
                    run_benchmark, SuccessCriteria, evaluate_success,
                    detect_gaming)
fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL") + ": " + name)
    if not cond: fails.append(name)

m = compute_metrics(PeriodMetrics("p", 4, (10, 20, 30, 40), 1, 1, 8, 4.0, 200))
check("median lead time computed", m["median_lead_time_hours"] == 25.0)
check("escaped defect rate computed", m["escaped_defect_rate"] == 0.25)
cases = [BenchmarkCase(f"C{i}", "t", "easy", i < 9, 5, 10) for i in range(10)]
b = run_benchmark(cases)
check("benchmark pass rate", b["pass_rate"] == 0.9)
try:
    run_benchmark(cases[:5]); small = False
except ValueError:
    small = True
check("too-small benchmark rejected (cherry-pick guard)", small)
ok, checks = evaluate_success(SuccessCriteria(0.8, 0.1, 30, 60), b,
                              compute_metrics(PeriodMetrics(
                                  "p", 10, tuple([20]*10), 0, 0, 20, 5.0, 500)))
check("all success criteria met", ok and all(checks.values()))
before = compute_metrics(PeriodMetrics("b", 10, tuple([30]*10), 0, 0, 40, 20.0, 800))
gamed = compute_metrics(PeriodMetrics("g", 40, tuple([3]*40), 8, 12, 40, 2.0, 400))
gaming, reasons = detect_gaming(before, gamed)
check("throughput bought with defects flagged as gaming", gaming and bool(reasons))
honest = compute_metrics(PeriodMetrics("h", 14, tuple([18]*14), 0, 0, 44, 18.0, 840))
gaming, _ = detect_gaming(before, honest)
check("honest improvement not flagged", not gaming)
print("GATE:", "PASS" if not fails else "FAIL")
sys.exit(1 if fails else 0)
