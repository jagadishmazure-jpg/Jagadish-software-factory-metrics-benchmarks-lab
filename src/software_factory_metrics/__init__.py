"""Metrics, benchmarks and anti-gaming checks (offline, fictional)."""
from .core import (PeriodMetrics, compute_metrics, BenchmarkCase,
                   run_benchmark, SuccessCriteria, evaluate_success,
                   detect_gaming)
__all__=["PeriodMetrics","compute_metrics","BenchmarkCase","run_benchmark",
         "SuccessCriteria","evaluate_success","detect_gaming"]
