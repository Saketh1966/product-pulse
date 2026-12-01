"""Automated tests for ProductPulse analytics, A/B experimentation, RICE scoring, and API routes."""

from __future__ import annotations

from fastapi.testclient import TestClient

from product_pulse.engine import (
    ABTestRequest,
    ExperimentDesignRequest,
    PRDGenRequest,
    ProductPulseEngine,
)
from product_pulse.main import create_app


def test_ab_significance_and_sample_size() -> None:
    eng = ProductPulseEngine()
    res = eng.evaluate_ab_test(
        ABTestRequest(
            control_visitors=2500,
            control_conversions=325,
            variant_visitors=2500,
            variant_conversions=395,
            alpha=0.05,
        )
    )
    assert res["control_rate_pct"] == 13.0
    assert res["variant_rate_pct"] == 15.8
    assert res["relative_lift_pct"] > 20.0
    assert res["statistically_significant"] is True
    assert res["p_value"] < 0.01
    assert res["recommendation"] == "Ship Variant"

    design = eng.sample_size_calculator(
        ExperimentDesignRequest(baseline_rate=0.13, mde_relative_pct=15.0, alpha=0.05, power=0.80)
    )
    assert design["sample_size_per_arm"] > 3000
    assert design["total_sample_required"] == design["sample_size_per_arm"] * 2


def test_rice_ordering_and_synthetic_disclaimers() -> None:
    eng = ProductPulseEngine()
    roadmap = eng.prioritized_roadmap()
    scores = [r["rice_score"] for r in roadmap]
    assert scores == sorted(scores, reverse=True)
    assert roadmap[0]["id"] == "F-101"

    overview = eng.analytics_overview()
    assert overview["is_synthetic"] is True
    assert "synthetic" in overview["disclaimer"].lower()
    assert len(overview["funnel"]) == 5
    assert len(overview["cohorts"]) == 4

    fb = eng.feedback_summary()
    assert fb["is_synthetic"] is True
    assert fb["sentiments"]["negative"] == 2

    prd = eng.generate_prd(PRDGenRequest(feature_title="CLI Key Tester"))
    assert "# PRD: CLI Key Tester" in prd["markdown"]


def test_fastapi_endpoints_end_to_end() -> None:
    client = TestClient(create_app())

    r_health = client.get("/api/v1/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_analytics = client.get("/api/v1/analytics")
    assert r_analytics.status_code == 200
    assert r_analytics.json()["is_synthetic"] is True

    r_ab = client.post(
        "/api/v1/ab-test",
        json={
            "control_visitors": 1000,
            "control_conversions": 120,
            "variant_visitors": 1000,
            "variant_conversions": 122,
            "alpha": 0.05,
        },
    )
    assert r_ab.status_code == 200
    assert r_ab.json()["statistically_significant"] is False
    assert r_ab.json()["recommendation"] == "Continue Testing / Hold"

    r_add = client.post(
        "/api/v1/roadmap",
        json={
            "id": "F-999",
            "title": "Instant SDK Doctor",
            "quarter": "Q1",
            "reach": 2000,
            "impact": 3.0,
            "confidence": 0.9,
            "effort": 1.0,
            "status": "planned",
        },
    )
    assert r_add.status_code == 200
    assert r_add.json()["items"][0]["id"] == "F-999"

    r_strat = client.post("/api/v1/strategy/ask", json={"question": "What should we ship first in Q1?"})
    assert r_strat.status_code == 200
    assert r_strat.json()["is_synthetic_context"] is True
