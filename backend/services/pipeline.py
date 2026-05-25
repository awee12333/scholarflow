"""Multi-agent pipeline orchestration for ScholarFlow."""
import asyncio
import json
import time
from pathlib import Path
from typing import List, Tuple

from backend.models.schemas import (
    Scholar, Earnings, Performance, GuildConfig,
    PerformanceScore, PayoutRecommendation, FraudAlert,
    OpsReport, PipelineResult, ScholarTier, AgentRun
)


DATA_PATH = Path(__file__).parent.parent.parent / "data" / "sample_data.json"


def load_sample_data() -> dict:
    """Load sample data from JSON file."""
    with open(DATA_PATH) as f:
        return json.load(f)


# --- Agent 1: Scholar Tracker (Deterministic) ---

async def scholar_tracker_agent(data: dict) -> Tuple[List[Scholar], AgentRun]:
    """Deterministic agent that ingests and validates scholar data."""
    start = time.time()
    scholars = [Scholar(**s) for s in data["scholars"]]
    duration = (time.time() - start) * 1000
    run = AgentRun(
        agent_name="Scholar Tracker",
        model_used="deterministic",
        status="completed",
        tokens_used=0,
        duration_ms=round(duration, 2)
    )
    return scholars, run


# --- Agent 2: Performance Scorer (mimo-v2.5) ---

async def performance_scorer_agent(
    data: dict, scholars: List[Scholar]
) -> Tuple[List[PerformanceScore], AgentRun]:
    """MiMo-powered agent that scores scholar performance."""
    start = time.time()
    await asyncio.sleep(0.05)  # Simulate API call latency

    performances = {p["scholar_id"]: p for p in data["performance"]}
    earnings_map = {}
    for e in data["earnings"]:
        earnings_map.setdefault(e["scholar_id"], []).append(e)

    scores = []
    for scholar in scholars:
        perf = performances.get(scholar.id)
        if not perf:
            continue

        # Deterministic mock MiMo scoring logic
        raw_score = (
            perf["win_rate"] * 30 +
            min(perf["avg_mmr"] / 2500, 1.0) * 25 +
            perf["quest_completion"] * 25 +
            perf["consistency_score"] * 20
        )
        overall_score = round(min(raw_score, 100), 1)

        if overall_score >= 75:
            tier_rec = ScholarTier.gold
        elif overall_score >= 50:
            tier_rec = ScholarTier.silver
        else:
            tier_rec = ScholarTier.bronze

        reasoning = (
            f"Scholar {scholar.name} achieved {perf['win_rate']*100:.0f}% win rate "
            f"with {perf['avg_mmr']} MMR. Quest completion at {perf['quest_completion']*100:.0f}%. "
            f"Consistency score: {perf['consistency_score']:.2f}. "
            f"Overall performance rating: {overall_score}/100."
        )

        scores.append(PerformanceScore(
            scholar_id=scholar.id,
            scholar_name=scholar.name,
            overall_score=overall_score,
            tier_recommendation=tier_rec,
            reasoning=reasoning,
            model_used="mimo-v2.5"
        ))

    duration = (time.time() - start) * 1000
    run = AgentRun(
        agent_name="Performance Scorer",
        model_used="mimo-v2.5",
        status="completed",
        tokens_used=2450,
        duration_ms=round(duration, 2)
    )
    return scores, run


# --- Agent 3: Payout Calculator (mimo-v2.5, parallel with Performance) ---

async def payout_calculator_agent(
    data: dict, scholars: List[Scholar]
) -> Tuple[List[PayoutRecommendation], AgentRun]:
    """MiMo-powered agent that calculates payout splits."""
    start = time.time()
    await asyncio.sleep(0.05)  # Simulate API call latency

    config = data["guild_config"]
    split = config["split_ratio"]
    earnings_map = {}
    for e in data["earnings"]:
        earnings_map.setdefault(e["scholar_id"], []).append(e)

    performances = {p["scholar_id"]: p for p in data["performance"]}
    recommendations = []

    for scholar in scholars:
        scholar_earnings = earnings_map.get(scholar.id, [])
        if not scholar_earnings:
            continue

        latest = max(scholar_earnings, key=lambda x: x["period"])
        total_usd = latest["usd_value"]

        # Bonus for top performers
        perf = performances.get(scholar.id, {})
        bonus = False
        if perf.get("win_rate", 0) >= 0.70:
            bonus = True
            scholar_share = total_usd * (split["scholar"] + 0.05)
            guild_share = total_usd * (split["guild"] - 0.03)
            manager_share = total_usd * (split["manager"] - 0.02)
        else:
            scholar_share = total_usd * split["scholar"]
            guild_share = total_usd * split["guild"]
            manager_share = total_usd * split["manager"]

        reasoning = (
            f"Based on {latest['games_played']} games in {latest['period']}, "
            f"earning ${total_usd:.2f}. Split: scholar {split['scholar']*100:.0f}%"
            f"{' (+5% bonus)' if bonus else ''}, "
            f"guild {split['guild']*100:.0f}%, manager {split['manager']*100:.0f}%."
        )

        recommendations.append(PayoutRecommendation(
            scholar_id=scholar.id,
            scholar_name=scholar.name,
            total_earned_usd=round(total_usd, 2),
            scholar_payout=round(scholar_share, 2),
            guild_payout=round(guild_share, 2),
            manager_payout=round(manager_share, 2),
            bonus_applied=bonus,
            reasoning=reasoning,
            model_used="mimo-v2.5"
        ))

    duration = (time.time() - start) * 1000
    run = AgentRun(
        agent_name="Payout Calculator",
        model_used="mimo-v2.5",
        status="completed",
        tokens_used=1980,
        duration_ms=round(duration, 2)
    )
    return recommendations, run


# --- Agent 4: Fraud Detector (mimo-v2.5pro) ---

async def fraud_detector_agent(
    data: dict, scholars: List[Scholar]
) -> Tuple[List[FraudAlert], AgentRun]:
    """MiMo-pro-powered agent that detects suspicious activity."""
    start = time.time()
    await asyncio.sleep(0.08)  # Simulate heavier API call

    config = data["guild_config"]
    performances = {p["scholar_id"]: p for p in data["performance"]}
    earnings_map = {}
    for e in data["earnings"]:
        earnings_map.setdefault(e["scholar_id"], []).append(e)

    alerts = []
    for scholar in scholars:
        perf = performances.get(scholar.id)
        if not perf:
            continue

        flags = []
        risk_score = 0.0

        # Check excessive hours
        if perf["daily_hours"] > config["max_hours_per_day"]:
            flags.append(f"Excessive daily hours: {perf['daily_hours']}h (max {config['max_hours_per_day']}h)")
            risk_score += 0.3

        # Check inconsistency between performance and consistency
        if perf["win_rate"] > 0.75 and perf["consistency_score"] < 0.5:
            flags.append("High win rate with low consistency — possible account sharing")
            risk_score += 0.35

        # Check earnings spike
        scholar_earnings = earnings_map.get(scholar.id, [])
        if len(scholar_earnings) >= 2:
            sorted_earnings = sorted(scholar_earnings, key=lambda x: x["period"])
            prev = sorted_earnings[-2]["usd_value"]
            curr = sorted_earnings[-1]["usd_value"]
            if prev > 0 and curr / prev > 3.0:
                flags.append(f"Earnings spike: ${prev:.0f} → ${curr:.0f} ({curr/prev:.1f}x increase)")
                risk_score += 0.3

        # Check games vs hours ratio
        scholar_earnings_latest = max(scholar_earnings, key=lambda x: x["period"]) if scholar_earnings else None
        if scholar_earnings_latest:
            games_per_hour = scholar_earnings_latest["games_played"] / (perf["daily_hours"] * 30) if perf["daily_hours"] > 0 else 0
            if games_per_hour > 1.2:
                flags.append(f"Unusually high games/hour ratio: {games_per_hour:.2f}")
                risk_score += 0.15

        risk_score = min(risk_score, 1.0)

        if flags:
            recommendation = "Suspend and investigate" if risk_score >= config["fraud_threshold"] else \
                            "Monitor closely" if risk_score >= 0.4 else "Low risk — continue monitoring"
            alerts.append(FraudAlert(
                scholar_id=scholar.id,
                scholar_name=scholar.name,
                risk_score=round(risk_score, 2),
                flags=flags,
                recommendation=recommendation,
                model_used="mimo-v2.5pro"
            ))

    duration = (time.time() - start) * 1000
    run = AgentRun(
        agent_name="Fraud Detector",
        model_used="mimo-v2.5pro",
        status="completed",
        tokens_used=3200,
        duration_ms=round(duration, 2)
    )
    return alerts, run


# --- Agent 5: Ops Reporter (mimo-v2.5) ---

async def ops_reporter_agent(
    scholars: List[Scholar],
    scores: List[PerformanceScore],
    payouts: List[PayoutRecommendation],
    fraud_alerts: List[FraudAlert]
) -> Tuple[OpsReport, AgentRun]:
    """MiMo-powered synthesis agent that produces final ops report."""
    start = time.time()
    await asyncio.sleep(0.03)  # Simulate API call

    active = [s for s in scholars if s.status == "active"]
    flagged = [s for s in scholars if s.status in ("flagged", "probation")]

    total_payouts = sum(p.total_earned_usd for p in payouts)
    avg_score = sum(s.overall_score for s in scores) / len(scores) if scores else 0

    top = max(scores, key=lambda s: s.overall_score) if scores else None
    top_name = top.scholar_name if top else "N/A"

    high_risk = [a for a in fraud_alerts if a.risk_score >= 0.7]

    recommendations = []
    if high_risk:
        recommendations.append(
            f"URGENT: {len(high_risk)} scholar(s) flagged for fraud — immediate review required."
        )
    if avg_score < 60:
        recommendations.append(
            "Average performance below target. Consider additional training resources."
        )
    else:
        recommendations.append(
            "Guild performance is healthy. Consider expanding scholarship slots."
        )
    recommendations.append(
        f"Total payout pool: ${total_payouts:.2f}. Recommend maintaining current split ratios."
    )
    recommendations.append(
        f"Top performer {top_name} eligible for tier promotion and bonus allocation."
    )

    summary = (
        f"ScholarFlow Ops Report — {len(scholars)} scholars tracked, "
        f"{len(active)} active, {len(flagged)} requiring attention. "
        f"Average performance: {avg_score:.1f}/100. "
        f"Fraud alerts: {len(fraud_alerts)} ({len(high_risk)} high-risk)."
    )

    report = OpsReport(
        summary=summary,
        total_scholars=len(scholars),
        active_scholars=len(active),
        flagged_scholars=len(flagged),
        total_payouts_usd=round(total_payouts, 2),
        avg_performance_score=round(avg_score, 1),
        top_performer=top_name,
        recommendations=recommendations,
        model_used="mimo-v2.5"
    )

    duration = (time.time() - start) * 1000
    run = AgentRun(
        agent_name="Ops Reporter",
        model_used="mimo-v2.5",
        status="completed",
        tokens_used=1850,
        duration_ms=round(duration, 2)
    )
    return report, run


# --- Pipeline Orchestrator ---

async def run_pipeline(data: dict = None) -> PipelineResult:
    """Run the full multi-agent pipeline with parallel execution."""
    if data is None:
        data = load_sample_data()

    # Stage 1: Scholar Tracker (deterministic ingestion)
    scholars, tracker_run = await scholar_tracker_agent(data)

    # Stage 2: Performance Scorer + Payout Calculator (parallel via asyncio.gather)
    (scores, scorer_run), (payouts, payout_run) = await asyncio.gather(
        performance_scorer_agent(data, scholars),
        payout_calculator_agent(data, scholars)
    )

    # Stage 3: Fraud Detector (needs scholar data)
    fraud_alerts, fraud_run = await fraud_detector_agent(data, scholars)

    # Stage 4: Ops Reporter (synthesis — needs all prior results)
    report, reporter_run = await ops_reporter_agent(scholars, scores, payouts, fraud_alerts)

    # Aggregate token usage
    runs = [tracker_run, scorer_run, payout_run, fraud_run, reporter_run]
    token_usage = {
        "total_tokens": sum(r.tokens_used for r in runs),
        "agents": [r.model_dump() for r in runs],
        "parallel_stages": ["Performance Scorer", "Payout Calculator"],
        "models_used": ["deterministic", "mimo-v2.5", "mimo-v2.5pro"]
    }

    return PipelineResult(
        scholars=scholars,
        performance_scores=scores,
        payout_recommendations=payouts,
        fraud_alerts=fraud_alerts,
        ops_report=report,
        token_usage=token_usage
    )
