<div align="center">
  <img src="assets/banner.svg" alt="ProductPulse Banner" width="100%" />
</div>

# ProductPulse

**AI-Native Product Analytics, Statistical Experimentation, RICE Prioritization & PRD Workspace**

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![React + TypeScript](https://img.shields.io/badge/React-18-61dafb.svg)](https://react.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Demonstration Notice:** All funnel, cohort retention, user journey, KPI, and customer feedback records bundled in the default workspace are **clearly labeled synthetic demonstration data** (`is_synthetic: true`).

---

## Dashboard Preview

![ProductPulse Overview](assets/productpulse_overview.png)

---

## Core Capabilities

- **Product Analytics & Funnels**: 5-step onboarding funnel analysis, top user journey path timings, and weekly cohort retention heat matrix.
- **Frequentist A/B Testing & Power Design**: Two-proportion Z-test significance evaluation (`p_value`, relative lift, Ship/Hold recommendation) plus `alpha`/`power` MDE sample-size calculator via `scipy.stats`.
- **RICE Roadmap Management**: Dynamic scoring `(Reach * Impact * Confidence) / Effort`, priority sorting, and API mutations (`GET`/`POST /api/v1/roadmap`).
- **Feedback Synthesis & PRD Studio**: Theme/sentiment aggregation alongside interactive PRD Markdown generation and a synthetic-grounded strategy assistant.
- **Complete PM Case Study**: Full product case study covering personas, North Star + guardrail metrics, user stories, PRD, and Q1-Q3 roadmap in [`docs/PRODUCT_CASE_STUDY.md`](docs/PRODUCT_CASE_STUDY.md).

---

## Measured Benchmarks (Local CPU, 1,000 Iterations)

Measured via `benchmarks/run_benchmarks.py`:

| Operation | Average Latency |
| --- | --- |
| Two-Proportion A/B Z-Test (`evaluate_ab_test`) | `0.0396 ms` |
| Sample Size & Power Calculator (`sample_size_calculator`) | `0.1108 ms` |
| RICE Roadmap Scoring & Sort (`prioritized_roadmap`) | `0.0105 ms` |
| Full Dashboard Evaluation Suite | `0.0823 ms` |

---

## Quickstart

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -e . --no-build-isolation --no-deps

# Start API + UI
uvicorn product_pulse.main:app --host 127.0.0.1 --port 8021

# Run tests & benchmarks
pytest -v
python benchmarks/run_benchmarks.py
```

---

## Documentation

- [`docs/PRD.md`](docs/PRD.md)
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/PRODUCT_CASE_STUDY.md`](docs/PRODUCT_CASE_STUDY.md)
- [`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md)
