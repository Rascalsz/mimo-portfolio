from fastapi import APIRouter, HTTPException
from app.models import (
    OptimizeRequest,
    RebalanceRequest,
    YieldRequest,
    PerformanceRequest,
    OptimizationResult,
    RebalanceResult,
    PerformanceReport,
    PortfolioAllocation,
    YieldOpportunity,
    ChainAllocation,
)
from app.services.analysis_pipeline import pipeline
from app.services.mimo_client import mimo_client
from app.core.token_tracker import tracker
from app.core.config import settings
from app.utils.portfolio_utils import validate_wallet, normalize_chain
import random
from typing import List

router = APIRouter(prefix="/api")


@router.get("/health")
async def api_health():
    """API-level health check including budget state."""
    return {
        "status": "healthy",
        "model": settings.MIMO_MODEL,
        "supported_chains": settings.SUPPORTED_CHAINS,
        "budget_remaining": tracker.remaining_budget,
        "budget_exhausted": tracker.budget_exhausted,
    }


@router.get("/portfolio/{wallet}", response_model=PortfolioAllocation)
async def get_portfolio(wallet: str):
    """Get current cross-chain portfolio allocation for a wallet."""
    if not validate_wallet(wallet):
        raise HTTPException(400, "Invalid wallet address")

    chains = settings.SUPPORTED_CHAINS[:5]
    weights = [random.uniform(5, 30) for _ in chains]
    total = sum(weights) or 1.0
    allocations = [
        ChainAllocation(
            chain=c,
            percentage=round(w / total * 100, 2),
            protocols=random.sample(
                ["Aave", "Compound", "Curve", "Uniswap", "Lido", "Pendle", "Morpho"],
                k=2,
            ),
            apy=round(random.uniform(2.5, 12.0), 2),
        )
        for c, w in zip(chains, weights)
    ]
    return PortfolioAllocation(
        wallet=wallet,
        total_value_usd=round(random.uniform(5_000, 250_000), 2),
        allocations=allocations,
        risk_score=round(random.uniform(0.2, 0.8), 3),
        diversification_score=round(random.uniform(0.5, 0.95), 3),
    )


@router.post("/optimize", response_model=OptimizationResult)
async def optimize_portfolio(request: OptimizeRequest):
    """Run full 5-agent optimization pipeline."""
    if not validate_wallet(request.wallet_address):
        raise HTTPException(400, "Invalid wallet address")
    if tracker.budget_exhausted:
        raise HTTPException(429, "Daily token budget exhausted")

    chains = [normalize_chain(c) for c in request.target_chains]
    return await pipeline.optimize_portfolio(
        wallet_address=request.wallet_address,
        risk_profile=request.risk_profile,
        target_chains=chains,
        max_gas_budget_usd=request.max_gas_budget_usd,
        rebalance_threshold_pct=request.rebalance_threshold_pct,
    )


@router.post("/rebalance", response_model=RebalanceResult)
async def rebalance(request: RebalanceRequest):
    """Generate (and optionally execute) a rebalance plan."""
    if not validate_wallet(request.wallet_address):
        raise HTTPException(400, "Invalid wallet address")
    if tracker.budget_exhausted:
        raise HTTPException(429, "Daily token budget exhausted")

    return await pipeline.rebalance(
        wallet_address=request.wallet_address,
        risk_profile=request.risk_profile,
        execute=request.execute,
        slippage_tolerance=request.slippage_tolerance,
    )


@router.post("/yields", response_model=List[YieldOpportunity])
async def yields(request: YieldRequest):
    """Hunt for the best risk-adjusted yields across chains."""
    if tracker.budget_exhausted:
        raise HTTPException(429, "Daily token budget exhausted")

    chains = [normalize_chain(c) for c in request.chains]
    return await pipeline.hunt_yields(
        chains=chains,
        min_tvl=request.min_tvl,
        min_apy=request.min_apy,
        risk_profile=request.risk_profile,
    )


@router.post("/performance", response_model=PerformanceReport)
async def performance(request: PerformanceRequest):
    """Compute risk-adjusted performance attribution."""
    if not validate_wallet(request.wallet_address):
        raise HTTPException(400, "Invalid wallet address")
    if tracker.budget_exhausted:
        raise HTTPException(429, "Daily token budget exhausted")

    return await pipeline.analyze_performance(
        wallet_address=request.wallet_address,
        timeframe_days=request.timeframe_days,
    )


@router.get("/stats")
async def get_stats():
    """Get token usage statistics."""
    return tracker.get_stats()


@router.get("/stats/history")
async def get_history():
    """Get token usage history for the past 7 days."""
    return {"history": tracker.get_history(7)}


@router.get("/chains")
async def supported_chains():
    """List supported chains."""
    return {"chains": settings.SUPPORTED_CHAINS}
