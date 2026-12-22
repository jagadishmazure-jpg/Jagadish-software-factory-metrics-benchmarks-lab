"""Worked example: NorthHarvest fictional factory, two periods + benchmark."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from software_factory_metrics import (PeriodMetrics, compute_metrics, BenchmarkCase,
                    run_benchmark, SuccessCriteria, evaluate_success,
                    detect_gaming)

before = compute_metrics(PeriodMetrics(
    "before", 10, (30, 34, 28, 40, 26, 32, 38, 29, 35, 31), 1, 2, 46, 25.0, 900))
after = compute_metrics(PeriodMetrics(
    "after", 16, (12, 14, 11, 16, 13, 12, 15, 10, 14, 13, 12, 16, 11, 13, 14, 12),
    0, 1, 52, 20.0, 960))
print("before:", before)
print("after: ", after)
print("gaming check:", detect_gaming(before, after))

cases = [BenchmarkCase(f"BC-{i:02d}", f"task {i}",
                       ["easy", "medium", "hard"][i % 3],
                       passed=(i % 5 != 4), minutes=8 + i, cost_units=12.0)
         for i in range(15)]
bench = run_benchmark(cases)
print("benchmark:", bench)
print("success:", evaluate_success(SuccessCriteria(0.75, 0.05, 24.0, 80.0),
                                   bench, after))
gamed = compute_metrics(PeriodMetrics(
    "gamed", 30, tuple([4] * 30), 6, 9, 30, 3.0, 300))
print("gamed period:", gamed)
print("gaming check (gamed):", detect_gaming(before, gamed))
