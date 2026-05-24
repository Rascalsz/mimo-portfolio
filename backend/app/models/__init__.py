from pydantic import BaseModel
from typing import List, Optional, Dict
from enum import Enum


class RiskProfile(str, Enum):
    CONSERVATIVE = "conservative"
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"


class ChainAllocation(BaseModel):
    chain: str
    percentage: float
    protocols: List[str] = []
    apy: float = 0.0


class PortfolioRequest(BaseModel):
    wallet_address: str
    chains: List[str] = ["ethereum", "arbitrum", "optimism", "polygon"]


class OptimizeRequest(BaseModel):
    wallet_address: str
    risk_profile: RiskProfile = RiskProfile.BALANCED
    target_chains: List[str] = ["ethereum", "arbitrum", "optimism", "polygon", "base"]
    max_gas_budget_usd: float = 50.0
    rebalance_threshold_pct: float = 5.0


class RebalanceRequest(BaseModel):
    wallet_address: str
    risk_profile: RiskProfile = RiskProfile.BALANCED
    execute: bool = False
    slippage_tolerance: float = 0.5


class YieldRequest(BaseModel):
    chains: List[str] = ["ethereum", "arbitrum", "optimism", "polygon", "base"]
    min_tvl: float = 1_000_000
    min_apy: float = 2.0
    risk_profile: RiskProfile = RiskProfile.BALANCED


class PerformanceRequest(BaseModel):
    wallet_address: str
    timeframe_days: int = 30


class PortfolioAllocation(BaseModel):
    wallet: str
    total_value_usd: float
    allocations: List[ChainAllocation]
    risk_score: float
    diversification_score: float


class OptimizationResult(BaseModel):
    wallet: str
    current_allocation: List[ChainAllocation]
    suggested_allocation: List[ChainAllocation]
    expected_apy_improvement: float
    risk_reduction_pct: float
    estimated_gas_cost_usd: float
    rebalance_steps: List[str]
    agents_used: int
    tokens_consumed: int
    analysis_time_ms: int


class RebalanceResult(BaseModel):
    wallet: str
    trades: List[Dict]
    estimated_gas_usd: float
    expected_improvement_pct: float
    risk_profile: RiskProfile
    agents_used: int
    tokens_consumed: int


class YieldOpportunity(BaseModel):
    protocol: str
    chain: str
    pool: str
    apy: float
    tvl: float
    risk_score: float
    il_risk: str


class PerformanceReport(BaseModel):
    wallet: str
    timeframe_days: int
    total_return_pct: float
    sharpe_ratio: float
    max_drawdown_pct: float
    best_chain: str
    worst_chain: str
    summary: str
    agents_used: int
    tokens_consumed: int
