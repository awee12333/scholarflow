"""Pydantic schemas for ScholarFlow data models."""
from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from enum import Enum


class ScholarStatus(str, Enum):
    active = "active"
    probation = "probation"
    flagged = "flagged"
    suspended = "suspended"


class ScholarTier(str, Enum):
    gold = "gold"
    silver = "silver"
    bronze = "bronze"


class Scholar(BaseModel):
    id: str
    name: str
    wallet: str
    joined: str
    region: str
    tier: ScholarTier
    status: ScholarStatus


class Earnings(BaseModel):
    scholar_id: str
    period: str
    slp_earned: int
    axs_earned: float
    usd_value: float
    games_played: int


class Performance(BaseModel):
    scholar_id: str
    win_rate: float
    avg_mmr: int
    daily_hours: float
    quest_completion: float
    consistency_score: float


class GuildSplit(BaseModel):
    guild: float
    scholar: float
    manager: float


class GuildConfig(BaseModel):
    name: str
    split_ratio: GuildSplit
    min_games_per_day: int
    max_hours_per_day: int
    fraud_threshold: float


class PerformanceScore(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    scholar_id: str
    scholar_name: str
    overall_score: float = Field(ge=0, le=100)
    tier_recommendation: ScholarTier
    reasoning: str
    model_used: str = "mimo-v2.5"


class PayoutRecommendation(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    scholar_id: str
    scholar_name: str
    total_earned_usd: float
    scholar_payout: float
    guild_payout: float
    manager_payout: float
    bonus_applied: bool = False
    reasoning: str
    model_used: str = "mimo-v2.5"


class FraudAlert(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    scholar_id: str
    scholar_name: str
    risk_score: float = Field(ge=0, le=1.0)
    flags: List[str]
    recommendation: str
    model_used: str = "mimo-v2.5pro"


class OpsReport(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    summary: str
    total_scholars: int
    active_scholars: int
    flagged_scholars: int
    total_payouts_usd: float
    avg_performance_score: float
    top_performer: str
    recommendations: List[str]
    model_used: str = "mimo-v2.5"


class PipelineResult(BaseModel):
    scholars: List[Scholar]
    performance_scores: List[PerformanceScore]
    payout_recommendations: List[PayoutRecommendation]
    fraud_alerts: List[FraudAlert]
    ops_report: OpsReport
    token_usage: dict = {}


class AgentRun(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    agent_name: str
    model_used: str
    status: str = "completed"
    tokens_used: int = 0
    duration_ms: float = 0
