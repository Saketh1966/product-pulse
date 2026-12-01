"""Micro-benchmarks for ProductPulse analytical engines."""

from __future__ import annotations

import json
import time
from statistics import mean

from product_pulse.engine import (
    ABTestRequest,
    ExperimentDesignRequest,
    PRDGenRequest,
    ProductPulseEngine,
)


def main() -> None:
    eng = ProductPulseEngine()

    ab_req = ABTestRequest()
    design_req = ExperimentDesignRequest()
    prd_req = PRDGenRequest(feature_title="Interactive Onboarding Telemetry")

    n_runs = 1000

    t0 = time.perf_counter()
    for _ in range(n_runs):
        eng.evaluate_ab_test(ab_req)
    ab_ms = ((time.perf_counter() - t0) / n_runs) * 1000.0

    t0 = time.perf_counter()
    for _ in range(n_runs):
        eng.sample_size_calculator(design_req)
    power_ms = ((time.perf_counter() - t0) / n_runs) * 1000.0

    t0 = time.perf_counter()
    for _ in range(n_runs):
        eng.prioritized_roadmap()
    rice_ms = ((time.perf_counter() - t0) / n_runs) * 1000.0

    t0 = time.perf_counter()
    for _ in range(n_runs):
        eng.analytics_overview()
        eng.feedback_summary()
        eng.generate_prd(prd_req)
    suite_ms = ((time.perf_counter() - t0) / n_runs) * 1000.0

    result = {
        "iterations": n_runs,
        "ab_ztest_avg_ms": round(ab_ms, 4),
        "power_calc_avg_ms": round(power_ms, 4),
        "rice_sort_avg_ms": round(rice_ms, 4),
        "full_dashboard_eval_avg_ms": round(mean([ab_ms + power_ms + rice_ms, suite_ms]), 4),
        "notes": "Measured locally on CPU using synthetic demonstration datasets.",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
