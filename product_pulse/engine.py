"""Product analytics, cohort/funnel computation, A/B significance & power, RICE scoring, feedback, and PRD generation."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from pydantic import BaseModel, Field
from scipy import stats


class ABTestRequest(BaseModel):
    control_visitors: int = Field(default=2500, gt=10)
    control_conversions: int = Field(default=325, ge=0)
    variant_visitors: int = Field(default=2500, gt=10)
    variant_conversions: int = Field(default=395, ge=0)
    alpha: float = Field(default=0.05, gt=0.001, lt=0.25)


class ExperimentDesignRequest(BaseModel):
    baseline_rate: float = Field(default=0.13, gt=0.01, lt=0.95)
    mde_relative_pct: float = Field(default=15.0, gt=1.0, le=100.0)
    alpha: float = 0.05
    power: float = 0.80


class FeatureItem(BaseModel):
    id: str
    title: str
    quarter: str = "Q1"
    reach: int = Field(ge=1)
    impact: float = Field(ge=0.25, le=3.0)
    confidence: float = Field(ge=0.1, le=1.0)
    effort: float = Field(ge=0.5)
    status: str = "planned"


class PRDGenRequest(BaseModel):
    feature_title: str
    target_persona: str = "Platform Engineer"
    north_star_metric: str = "Activation Rate"
    problem_context: str = "Drop-off during initial API key & SDK onboarding step."


class StrategyAskRequest(BaseModel):
    question: str


class ProductPulseEngine:
    def __init__(self) -> None:
        self.features: list[FeatureItem] = [
            FeatureItem(id="F-101", title="Interactive Quickstart SDK Wizard", quarter="Q1", reach=1200, impact=2.5, confidence=0.9, effort=2.0, status="in_progress"),
            FeatureItem(id="F-102", title="Live Webhook Event Debugger", quarter="Q1", reach=800, impact=2.0, confidence=0.85, effort=2.5, status="planned"),
            FeatureItem(id="F-103", title="Automated Rollout Guardrail Alerts", quarter="Q2", reach=600, impact=2.0, confidence=0.8, effort=3.0, status="planned"),
            FeatureItem(id="F-104", title="Slack Cohort Digest Bot", quarter="Q3", reach=450, impact=1.0, confidence=0.75, effort=1.5, status="backlog"),
        ]
        self.feedback_items: list[dict[str, str]] = [
            {"id": "FB-1", "segment": "Enterprise", "theme": "Onboarding", "sentiment": "negative", "quote": "[Synthetic Demo] Stuck configuring SDK environment variables for 25 minutes."},
            {"id": "FB-2", "segment": "Pro", "theme": "Observability", "sentiment": "positive", "quote": "[Synthetic Demo] Real-time event debugger saved our team hours during launch."},
            {"id": "FB-3", "segment": "Free", "theme": "Onboarding", "sentiment": "negative", "quote": "[Synthetic Demo] Would love one-click copyable curl + verification check."},
            {"id": "FB-4", "segment": "Pro", "theme": "Experimentation", "sentiment": "neutral", "quote": "[Synthetic Demo] Need sample-size calculator before launching pricing test."},
        ]

    def analytics_overview(self) -> dict[str, Any]:
        """Return clearly labeled synthetic funnel, journey, cohort retention, and KPI metrics."""
        funnel = [
            {"step": "1. Landing Visit", "users": 5000, "conversion_pct": 100.0},
            {"step": "2. Account Signup", "users": 2400, "conversion_pct": 48.0},
            {"step": "3. Workspace Created", "users": 1824, "conversion_pct": 36.5},
            {"step": "4. First API Key", "users": 1058, "conversion_pct": 21.2},
            {"step": "5. First Verified Event", "users": 680, "conversion_pct": 13.6},
        ]
        cohorts = [
            {"cohort": "2026-W41", "size": 520, "w0": 100, "w1": 62, "w2": 51, "w3": 46, "w4": 43},
            {"cohort": "2026-W42", "size": 580, "w0": 100, "w1": 65, "w2": 54, "w3": 49, "w4": 46},
            {"cohort": "2026-W43", "size": 610, "w0": 100, "w1": 68, "w2": 57, "w3": 52, "w4": None},
            {"cohort": "2026-W44", "size": 690, "w0": 100, "w1": 71, "w2": 60, "w3": None, "w4": None},
        ]
        journey_paths = [
            {"path": "Landing -> Signup -> Quickstart -> Verified Event", "users": 490, "median_min": 6.4},
            {"path": "Landing -> Signup -> Docs Search -> Drop-off", "users": 766, "median_min": 14.2},
            {"path": "Landing -> Signup -> Key Created -> Webhook Test -> Verified", "users": 190, "median_min": 9.1},
        ]
        return {
            "is_synthetic": True,
            "disclaimer": "All product funnel, cohort, and feedback metrics are synthetic demonstration data.",
            "kpis": {
                "weekly_active_workspaces": 1420,
                "activation_rate_pct": 28.3,
                "w4_retention_pct": 46.0,
                "nps_synthetic": 41,
            },
            "funnel": funnel,
            "cohorts": cohorts,
            "journey_paths": journey_paths,
        }

    def evaluate_ab_test(self, req: ABTestRequest) -> dict[str, Any]:
        p1 = req.control_conversions / req.control_visitors
        p2 = req.variant_conversions / req.variant_visitors
        p_pool = (req.control_conversions + req.variant_conversions) / (req.control_visitors + req.variant_visitors)
        se = math.sqrt(max(1e-12, p_pool * (1.0 - p_pool) * (1.0 / req.control_visitors + 1.0 / req.variant_visitors)))
        z_stat = (p2 - p1) / se
        p_val = float(2.0 * (1.0 - stats.norm.cdf(abs(z_stat))))
        rel_lift = ((p2 - p1) / max(1e-9, p1)) * 100.0
        return {
            "control_rate_pct": round(p1 * 100.0, 2),
            "variant_rate_pct": round(p2 * 100.0, 2),
            "relative_lift_pct": round(rel_lift, 2),
            "z_statistic": round(z_stat, 3),
            "p_value": round(p_val, 6),
            "statistically_significant": p_val < req.alpha,
            "recommendation": "Ship Variant" if (p_val < req.alpha and p2 > p1) else "Continue Testing / Hold",
        }

    def sample_size_calculator(self, req: ExperimentDesignRequest) -> dict[str, Any]:
        p1 = req.baseline_rate
        p2 = min(0.99, p1 * (1.0 + req.mde_relative_pct / 100.0))
        z_alpha = float(stats.norm.ppf(1.0 - req.alpha / 2.0))
        z_beta = float(stats.norm.ppf(req.power))
        p_bar = (p1 + p2) / 2.0
        n_per_arm = math.ceil(
            ((z_alpha * math.sqrt(2 * p_bar * (1 - p_bar)) + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2)
            / max(1e-12, (p2 - p1) ** 2)
        )
        return {"baseline_rate_pct": round(p1 * 100, 2), "target_rate_pct": round(p2 * 100, 2), "sample_size_per_arm": n_per_arm, "total_sample_required": n_per_arm * 2}

    def prioritized_roadmap(self) -> list[dict[str, Any]]:
        rows = []
        for f in self.features:
            rice = round((f.reach * f.impact * f.confidence) / f.effort, 1)
            rows.append({**f.model_dump(), "rice_score": rice})
        return sorted(rows, key=lambda r: -r["rice_score"])

    def feedback_summary(self) -> dict[str, Any]:
        themes: dict[str, int] = {}
        sentiments: dict[str, int] = {"positive": 0, "neutral": 0, "negative": 0}
        for item in self.feedback_items:
            themes[item["theme"]] = themes.get(item["theme"], 0) + 1
            sentiments[item["sentiment"]] = sentiments.get(item["sentiment"], 0) + 1
        return {"is_synthetic": True, "themes": themes, "sentiments": sentiments, "items": self.feedback_items}

    def generate_prd(self, req: PRDGenRequest) -> dict[str, str]:
        md = (
            f"# PRD: {req.feature_title}\n\n"
            f"- **Target Persona**: {req.target_persona}\n"
            f"- **Primary Metric**: {req.north_star_metric}\n"
            f"- **Problem**: {req.problem_context}\n\n"
            "## Proposed Scope (MVP)\n"
            "1. Guided setup flow with live verification ping\n"
            "2. Instrument funnel conversion & time-to-first-event\n"
            "3. Guardrail check via two-proportion A/B test (`alpha=0.05`, `power=0.80`)\n"
        )
        return {"markdown": md}

    def strategy_assistant(self, question: str) -> dict[str, Any]:
        top_feat = self.prioritized_roadmap()[0]
        return {
            "question": question,
            "is_synthetic_context": True,
            "recommendation": (
                f"Based on synthetic funnel drop-off (42% lost between Signup and First API Key) and feedback volume "
                f"(2 negative Onboarding quotes), prioritize **{top_feat['title']}** (RICE={top_feat['rice_score']}) "
                f"and validate activation lift using a powered A/B test."
            ),
        }
