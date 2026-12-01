"""FastAPI application for ProductPulse."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from product_pulse import __version__
from product_pulse.engine import (
    ABTestRequest,
    ExperimentDesignRequest,
    FeatureItem,
    PRDGenRequest,
    ProductPulseEngine,
    StrategyAskRequest,
)


def create_app() -> FastAPI:
    eng = ProductPulseEngine()
    app = FastAPI(title="ProductPulse", version=__version__)
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

    @app.get("/api/v1/health")
    async def health() -> dict[str, Any]:
        return {"status": "ok", "version": __version__, "features": len(eng.features)}

    @app.get("/api/v1/analytics")
    async def analytics() -> dict[str, Any]:
        return eng.analytics_overview()

    @app.post("/api/v1/ab-test")
    async def ab_test(body: ABTestRequest) -> dict[str, Any]:
        return eng.evaluate_ab_test(body)

    @app.post("/api/v1/experiment-design")
    async def exp_design(body: ExperimentDesignRequest) -> dict[str, Any]:
        return eng.sample_size_calculator(body)

    @app.get("/api/v1/roadmap")
    async def roadmap() -> dict[str, Any]:
        return {"items": eng.prioritized_roadmap()}

    @app.post("/api/v1/roadmap")
    async def add_feature(body: FeatureItem) -> dict[str, Any]:
        eng.features.append(body)
        return {"items": eng.prioritized_roadmap()}

    @app.get("/api/v1/feedback")
    async def feedback() -> dict[str, Any]:
        return eng.feedback_summary()

    @app.post("/api/v1/prd/generate")
    async def gen_prd(body: PRDGenRequest) -> dict[str, str]:
        return eng.generate_prd(body)

    @app.post("/api/v1/strategy/ask")
    async def strategy(body: StrategyAskRequest) -> dict[str, Any]:
        return eng.strategy_assistant(body.question)

    dist_dir = Path(__file__).resolve().parent.parent / "frontend" / "dist"
    if dist_dir.exists() and (dist_dir / "index.html").exists():
        assets_dir = dist_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str):
            if full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not found")
            candidate = dist_dir / full_path
            if full_path and candidate.exists() and candidate.is_file():
                return FileResponse(str(candidate))
            return FileResponse(str(dist_dir / "index.html"))

    return app


app = create_app()
