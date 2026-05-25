"""FastAPI application for ScholarFlow."""
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path

from backend.models.schemas import PipelineResult, PerformanceScore, PayoutRecommendation, FraudAlert, OpsReport
from backend.services.pipeline import run_pipeline, load_sample_data

app = FastAPI(
    title="ScholarFlow API",
    description="AI scholarship manager for GameFi ecosystems — multi-agent pipeline",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check and API info."""
    return {
        "name": "ScholarFlow",
        "version": "1.0.0",
        "status": "operational",
        "agents": [
            "Scholar Tracker (deterministic)",
            "Performance Scorer (mimo-v2.5)",
            "Payout Calculator (mimo-v2.5)",
            "Fraud Detector (mimo-v2.5pro)",
            "Ops Reporter (mimo-v2.5)"
        ]
    }


@app.get("/api/pipeline/run", response_model=PipelineResult)
async def run_full_pipeline():
    """Execute the full multi-agent pipeline."""
    try:
        result = await run_pipeline()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/scholars")
async def get_scholars():
    """Get all scholars from sample data."""
    data = load_sample_data()
    return {"scholars": data["scholars"]}


@app.get("/api/scholars/{scholar_id}/performance", response_model=PerformanceScore)
async def get_scholar_performance(scholar_id: str):
    """Get performance score for a specific scholar."""
    result = await run_pipeline()
    for score in result.performance_scores:
        if score.scholar_id == scholar_id:
            return score
    raise HTTPException(status_code=404, detail=f"Scholar {scholar_id} not found")


@app.get("/api/scholars/{scholar_id}/payout", response_model=PayoutRecommendation)
async def get_scholar_payout(scholar_id: str):
    """Get payout recommendation for a specific scholar."""
    result = await run_pipeline()
    for payout in result.payout_recommendations:
        if payout.scholar_id == scholar_id:
            return payout
    raise HTTPException(status_code=404, detail=f"Scholar {scholar_id} not found")


@app.get("/api/fraud/alerts")
async def get_fraud_alerts():
    """Get all fraud alerts."""
    result = await run_pipeline()
    return {"alerts": result.fraud_alerts, "total": len(result.fraud_alerts)}


@app.get("/api/report", response_model=OpsReport)
async def get_ops_report():
    """Get the operations report."""
    result = await run_pipeline()
    return result.ops_report


@app.get("/api/token-usage")
async def get_token_usage():
    """Get token usage statistics from the pipeline."""
    result = await run_pipeline()
    return result.token_usage


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Serve the static demo dashboard."""
    demo_path = Path(__file__).parent.parent / "demo.html"
    if demo_path.exists():
        return demo_path.read_text()
    return "<h1>Dashboard not found</h1>"
