# ProductPulse — Technical & Product Interview Guide

## 1. Product Sense & Metrics Framing
- **North Star Metric**: Verified First Event Activation Rate (`13.6%` across the synthetic 5-step onboarding funnel).
- **Guardrail Metrics**: Median time-to-first-event, Week-4 cohort retention (`46.0%`), and false-positive launch rate (`alpha = 0.05`).
- **Why Both Statistical Power & Two-Proportion Z-Tests Matter**: PMs frequently peek at p-values on underpowered cohorts. Pairing `evaluate_ab_test` with `sample_size_calculator` forces teams to verify Minimum Detectable Effect (`MDE`) sample requirements *before* calling winners.

## 2. Architecture & Engineering Tradeoffs
- **Stateless Analytical Engine (`ProductPulseEngine`)**: Uses `scipy.stats.norm` directly for Z-tests and inverse normal quantiles (`ppf`) rather than heavyweight statistical suites, giving sub-millisecond endpoint latency (`0.0396 ms` Z-test, `0.1108 ms` power calculation).
- **Explicit Synthetic Labeling**: Every analytics and feedback payload sets `is_synthetic: true` and surfaces a prominent UI banner so demonstration data is never mistaken for production telemetry.
- **RICE Prioritization**: Ranks roadmap candidates deterministically (`(Reach * Impact * Confidence) / Effort`), supporting live updates via `POST /api/v1/roadmap`.
