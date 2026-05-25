"""Tests for ScholarFlow pipeline and API."""
import asyncio
import json
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models.schemas import (
    Scholar, PerformanceScore, PayoutRecommendation,
    FraudAlert, OpsReport, PipelineResult, ScholarTier
)
from backend.services.pipeline import (
    run_pipeline, load_sample_data,
    scholar_tracker_agent, performance_scorer_agent,
    payout_calculator_agent, fraud_detector_agent,
    ops_reporter_agent
)


@pytest.fixture
def sample_data():
    return load_sample_data()


@pytest.fixture
def pipeline_result():
    return asyncio.run(run_pipeline())


# --- Test 1: Sample data loads correctly ---
def test_load_sample_data(sample_data):
    assert "scholars" in sample_data
    assert "earnings" in sample_data
    assert "performance" in sample_data
    assert "guild_config" in sample_data
    assert len(sample_data["scholars"]) == 5


# --- Test 2: Scholar Tracker agent ---
def test_scholar_tracker_agent(sample_data):
    scholars, run = asyncio.run(scholar_tracker_agent(sample_data))
    assert len(scholars) == 5
    assert all(isinstance(s, Scholar) for s in scholars)
    assert run.agent_name == "Scholar Tracker"
    assert run.model_used == "deterministic"


# --- Test 3: Performance Scorer agent ---
def test_performance_scorer_agent(sample_data):
    scholars, _ = asyncio.run(scholar_tracker_agent(sample_data))
    scores, run = asyncio.run(performance_scorer_agent(sample_data, scholars))
    assert len(scores) == 5
    assert all(isinstance(s, PerformanceScore) for s in scores)
    assert all(0 <= s.overall_score <= 100 for s in scores)
    assert run.model_used == "mimo-v2.5"


# --- Test 4: Payout Calculator agent ---
def test_payout_calculator_agent(sample_data):
    scholars, _ = asyncio.run(scholar_tracker_agent(sample_data))
    payouts, run = asyncio.run(payout_calculator_agent(sample_data, scholars))
    assert len(payouts) == 5
    assert all(isinstance(p, PayoutRecommendation) for p in payouts)
    # Verify split adds up approximately to total
    for p in payouts:
        total_split = p.scholar_payout + p.guild_payout + p.manager_payout
        assert abs(total_split - p.total_earned_usd) < 0.02
    assert run.model_used == "mimo-v2.5"


# --- Test 5: Fraud Detector agent ---
def test_fraud_detector_agent(sample_data):
    scholars, _ = asyncio.run(scholar_tracker_agent(sample_data))
    alerts, run = asyncio.run(fraud_detector_agent(sample_data, scholars))
    assert len(alerts) > 0  # PhantomFarmer should trigger alerts
    assert all(isinstance(a, FraudAlert) for a in alerts)
    assert all(0 <= a.risk_score <= 1.0 for a in alerts)
    assert run.model_used == "mimo-v2.5pro"
    # PhantomFarmer should be high risk
    phantom = next((a for a in alerts if a.scholar_name == "PhantomFarmer"), None)
    assert phantom is not None
    assert phantom.risk_score >= 0.7


# --- Test 6: Full pipeline execution ---
def test_full_pipeline(pipeline_result):
    assert isinstance(pipeline_result, PipelineResult)
    assert len(pipeline_result.scholars) == 5
    assert len(pipeline_result.performance_scores) == 5
    assert len(pipeline_result.payout_recommendations) == 5
    assert len(pipeline_result.fraud_alerts) > 0
    assert pipeline_result.ops_report is not None


# --- Test 7: Ops Reporter produces valid report ---
def test_ops_reporter(pipeline_result):
    report = pipeline_result.ops_report
    assert isinstance(report, OpsReport)
    assert report.total_scholars == 5
    assert report.active_scholars > 0
    assert report.total_payouts_usd > 0
    assert report.avg_performance_score > 0
    assert len(report.recommendations) >= 3
    assert report.model_used == "mimo-v2.5"


# --- Test 8: Token usage tracking ---
def test_token_usage(pipeline_result):
    usage = pipeline_result.token_usage
    assert usage["total_tokens"] > 0
    assert len(usage["agents"]) == 5
    assert "mimo-v2.5" in usage["models_used"]
    assert "mimo-v2.5pro" in usage["models_used"]
    assert "deterministic" in usage["models_used"]
    assert "Performance Scorer" in usage["parallel_stages"]
    assert "Payout Calculator" in usage["parallel_stages"]


# --- Test 9: Parallel execution works ---
def test_parallel_execution(sample_data):
    """Verify that Performance Scorer and Payout Calculator run in parallel."""
    import time
    scholars, _ = asyncio.run(scholar_tracker_agent(sample_data))

    async def run_parallel():
        start = time.time()
        await asyncio.gather(
            performance_scorer_agent(sample_data, scholars),
            payout_calculator_agent(sample_data, scholars)
        )
        return time.time() - start

    async def run_sequential():
        start = time.time()
        await performance_scorer_agent(sample_data, scholars)
        await payout_calculator_agent(sample_data, scholars)
        return time.time() - start

    parallel_time = asyncio.run(run_parallel())
    sequential_time = asyncio.run(run_sequential())
    # Parallel should be faster (or at least not significantly slower)
    assert parallel_time <= sequential_time + 0.01


# --- Test 10: Schema validation ---
def test_schema_validation():
    """Test that schemas reject invalid data."""
    with pytest.raises(Exception):
        PerformanceScore(
            scholar_id="test",
            scholar_name="test",
            overall_score=150,  # Over 100, should fail
            tier_recommendation="gold",
            reasoning="test"
        )


# --- Test 11: API endpoints (using TestClient) ---
def test_api_root():
    from fastapi.testclient import TestClient
    from backend.app import app
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "ScholarFlow"
    assert len(data["agents"]) == 5


def test_api_pipeline():
    from fastapi.testclient import TestClient
    from backend.app import app
    client = TestClient(app)
    response = client.get("/api/pipeline/run")
    assert response.status_code == 200
    data = response.json()
    assert "scholars" in data
    assert "performance_scores" in data
    assert "fraud_alerts" in data
    assert "ops_report" in data
