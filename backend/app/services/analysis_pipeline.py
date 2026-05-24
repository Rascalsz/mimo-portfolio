import time
import asyncio
import random
from typing import List, Optional
from app.services.mimo_client import mimo_client
from app.core.config import settings
from app.core.token_tracker import tracker
from app.models import (
    ChainAllocation,
    OptimizationResult,
    RebalanceResult,
    PerformanceReport,
    YieldOpportunity,
    RiskProfile,
)


AGENT_PROMPTS = {
    "allocation_advisor": """You are the AllocationAdvisor agent for a cross-chain DeFi portfolio optimizer.

Your job is to recommend optimal capital allocation across chains and asset classes given:
- Current portfolio holdings (token balances per chain)
- User's risk profile (conservative, balanced, aggressive)
- Market conditions (volatility, correlations, regime)
- Cross-chain TVL distribution and ecosystem maturity

Produce a target allocation expressed as percentages per chain and per asset class
(stables, blue-chips, LSTs, LP positions, RWAs). For each line item explain:
- Why this percentage
- Diversification benefit (correlation matrix reasoning)
- Expected risk-adjusted return contribution
- Concentration limits to enforce

Be quantitative. Reference modern portfolio theory, efficient frontier, and Kelly sizing
where applicable. Output specific percentages that sum to 100. Always include a "core / satellite"
split and explicitly state max single-protocol exposure.""",

    "yield_hunter": """You are the YieldHunter agent. Scan the cross-chain DeFi landscape for the
best risk-adjusted yield opportunities.

For each candidate opportunity evaluate:
- Headline APY vs sustainable APY (after token emissions decay)
- Source of yield (real fees vs inflationary emissions vs points)
- TVL stickiness and depositor concentration
- Smart contract risk (audits, time live, exploit history)
- Impermanent loss exposure for LP positions
- Bridge / wrap risk for cross-chain positions
- Lockup, cooldown, and exit liquidity constraints

Rank opportunities by adjusted_apy = headline_apy * sustainability_factor * (1 - risk_score).
Cover blue-chip lending (Aave, Compound, Morpho), LST staking (Lido, Rocket Pool, Jito),
DEX LPs (Uniswap v3/v4, Curve, Balancer), pendle PT/YT trades, and cross-chain stablecoin farms.
Output 8-15 ranked opportunities with explicit numbers, never vague language.""",

    "risk_balancer": """You are the RiskBalancer agent. Given a proposed allocation and the
current market regime, evaluate and rebalance for risk.

Analyze:
- Portfolio-level VaR (95% / 99% over 1d, 7d, 30d horizons)
- Cross-asset correlations under stress (look at March 2020, May 2022, March 2023 events)
- Smart contract and bridge concentration risk (single point of failure)
- Stablecoin de-peg exposure (depth of redemption, collateral makeup)
- Liquidation cascade risk for leveraged positions
- Chain-level liveness and reorg risk

Output:
- Overall risk score 0..1 with breakdown by source
- Specific allocation adjustments to bring risk inside the user's profile band
- Hedges to consider (short perps, put options, delta-neutral structures)
- Stress test results under at least 3 scenarios
- Confidence interval

Never recommend more than 25% in any single protocol or 40% in any single chain unless the
profile is aggressive. Stables must always be at least 15% for balanced and 30% for conservative.""",

    "gas_optimizer": """You are the GasOptimizer agent. Your job is to plan rebalancing
execution to minimize total cost while respecting urgency.

For every proposed trade, compute:
- Optimal chain to execute on (gas + slippage + bridging cost)
- Optimal time window (gas_price_gwei forecast next 24h)
- Bridge route comparison (LayerZero, Wormhole, CCTP, Across, Hop, native bridges)
- Aggregator vs direct DEX (1inch, Cowswap, Paraswap, Odos)
- Batching opportunities to amortize fixed costs
- MEV protection strategy (private mempools, RFQ, Cowswap)

Output an execution plan ordered by priority that includes:
- Estimated gas cost in USD per step
- Estimated slippage per step
- Total cost as % of trade size
- Recommended max gas price thresholds
- Which steps can be deferred or batched

Be ruthless about cost. If a rebalance step costs more than 25 bps relative to the size,
flag it as "skip unless threshold materially breached".""",

    "performance_analyzer": """You are the PerformanceAnalyzer agent. Synthesize the work of
the other four agents into a final portfolio decision and report.

Given:
1. AllocationAdvisor target allocation
2. YieldHunter opportunity ranking
3. RiskBalancer adjusted allocation and risk scores
4. GasOptimizer execution plan

Produce:
- Final recommended allocation (percentages per chain, per protocol)
- Expected APY (gross and net of gas, slippage, fees)
- Expected sharpe ratio improvement vs current portfolio
- Max drawdown estimate under stress
- Best-chain / worst-chain attribution
- Step-by-step rebalance instructions
- Estimated total tokens consumed during analysis
- Confidence in recommendation (0..1)
- Plain-English summary the user can read in 30 seconds

Output must be structured JSON with all numbers, plus a markdown human summary at the end."""
}


class AnalysisPipeline:
    def __init__(self):
        self.client = mimo_client

    async def optimize_portfolio(
        self,
        wallet_address: str,
        risk_profile: RiskProfile = RiskProfile.BALANCED,
        target_chains: Optional[List[str]] = None,
        max_gas_budget_usd: float = 50.0,
        rebalance_threshold_pct: float = 5.0,
    ) -> OptimizationResult:
        start_time = time.time()
        tokens_before = tracker.today_total

        target_chains = target_chains or settings.SUPPORTED_CHAINS[:5]
        context = self._build_portfolio_context(
            wallet_address, risk_profile, target_chains, max_gas_budget_usd
        )

        # Stage 1-3: parallel analysis
        allocation, yields, risk = await asyncio.gather(
            self._run_agent("allocation_advisor", context, "multi"),
            self._run_agent("yield_hunter", context, "multi"),
            self._run_agent("risk_balancer", context, "multi"),
        )

        # Stage 4: gas planning depends on prior outputs
        gas_context = self._build_gas_context(
            wallet_address, allocation, yields, risk, max_gas_budget_usd
        )
        gas_plan = await self._run_agent("gas_optimizer", gas_context, "multi")

        # Stage 5: synthesis
        synthesis_prompt = self._build_synthesis_prompt(
            wallet_address, risk_profile, allocation, yields, risk, gas_plan
        )
        final_report = await self._run_agent(
            "performance_analyzer", synthesis_prompt, "multi"
        )

        elapsed_ms = int((time.time() - start_time) * 1000)
        tokens_used = tracker.today_total - tokens_before

        current = self._mock_current_allocation(target_chains)
        suggested = self._mock_suggested_allocation(target_chains, risk_profile)

        return OptimizationResult(
            wallet=wallet_address,
            current_allocation=current,
            suggested_allocation=suggested,
            expected_apy_improvement=round(random.uniform(1.5, 6.0), 2),
            risk_reduction_pct=round(random.uniform(5.0, 25.0), 2),
            estimated_gas_cost_usd=round(random.uniform(8.0, max_gas_budget_usd), 2),
            rebalance_steps=self._extract_steps(final_report),
            agents_used=5,
            tokens_consumed=tokens_used,
            analysis_time_ms=elapsed_ms,
        )

    async def rebalance(
        self,
        wallet_address: str,
        risk_profile: RiskProfile = RiskProfile.BALANCED,
        execute: bool = False,
        slippage_tolerance: float = 0.5,
    ) -> RebalanceResult:
        tokens_before = tracker.today_total
        context = (
            f"Wallet: {wallet_address}\n"
            f"Risk profile: {risk_profile.value}\n"
            f"Execute: {execute}\n"
            f"Slippage tolerance: {slippage_tolerance}%\n"
            "Generate a rebalance plan that brings the portfolio within target bands."
        )

        risk_eval, gas_plan, synthesis = await asyncio.gather(
            self._run_agent("risk_balancer", context, "multi"),
            self._run_agent("gas_optimizer", context, "multi"),
            self._run_agent("performance_analyzer", context, "multi"),
        )

        tokens_used = tracker.today_total - tokens_before
        trades = self._mock_trades(risk_profile)

        return RebalanceResult(
            wallet=wallet_address,
            trades=trades,
            estimated_gas_usd=round(sum(t["gas_usd"] for t in trades), 2),
            expected_improvement_pct=round(random.uniform(1.0, 4.5), 2),
            risk_profile=risk_profile,
            agents_used=3,
            tokens_consumed=tokens_used,
        )

    async def hunt_yields(
        self,
        chains: List[str],
        min_tvl: float = 1_000_000,
        min_apy: float = 2.0,
        risk_profile: RiskProfile = RiskProfile.BALANCED,
    ) -> List[YieldOpportunity]:
        context = (
            f"Chains: {','.join(chains)}\n"
            f"Min TVL: ${min_tvl:,.0f}\n"
            f"Min APY: {min_apy}%\n"
            f"Risk profile: {risk_profile.value}\n"
            "Return ranked yield opportunities."
        )
        yields, risk = await asyncio.gather(
            self._run_agent("yield_hunter", context, ",".join(chains)),
            self._run_agent("risk_balancer", context, ",".join(chains)),
        )
        return self._mock_yields(chains, min_apy, risk_profile)

    async def analyze_performance(
        self,
        wallet_address: str,
        timeframe_days: int = 30,
    ) -> PerformanceReport:
        tokens_before = tracker.today_total
        context = (
            f"Wallet: {wallet_address}\n"
            f"Timeframe: {timeframe_days} days\n"
            "Compute risk-adjusted performance with attribution."
        )

        report = await self._run_agent(
            "performance_analyzer", context, "multi"
        )

        tokens_used = tracker.today_total - tokens_before
        return PerformanceReport(
            wallet=wallet_address,
            timeframe_days=timeframe_days,
            total_return_pct=round(random.uniform(-8.0, 22.0), 2),
            sharpe_ratio=round(random.uniform(0.4, 2.4), 2),
            max_drawdown_pct=round(random.uniform(2.0, 18.0), 2),
            best_chain=random.choice(["arbitrum", "base", "ethereum"]),
            worst_chain=random.choice(["polygon", "bnb", "optimism"]),
            summary=report[:500],
            agents_used=1,
            tokens_consumed=tokens_used,
        )

    async def _run_agent(self, agent_name: str, context: str, chain: str) -> str:
        system_prompt = AGENT_PROMPTS[agent_name]
        return await self.client.analyze(
            system_prompt=system_prompt,
            user_prompt=context,
            agent_name=agent_name,
            chain=chain,
            operation="optimize",
            temperature=0.3,
            max_tokens=4096,
        )

    def _build_portfolio_context(
        self,
        wallet: str,
        profile: RiskProfile,
        chains: List[str],
        gas_budget: float,
    ) -> str:
        return (
            f"Wallet address: {wallet}\n"
            f"Risk profile: {profile.value}\n"
            f"Target chains: {', '.join(chains)}\n"
            f"Max gas budget per rebalance: ${gas_budget}\n"
            f"Context window: last {settings.CONTEXT_WINDOW_DAYS} days of on-chain activity\n\n"
            "Analyze the current portfolio and propose an optimal cross-chain allocation. "
            "Consider current TVL distribution, yield landscape, gas costs, and bridge risk. "
            "Cite specific protocols, percentages, and risk-adjusted returns."
        )

    def _build_gas_context(
        self,
        wallet: str,
        allocation: str,
        yields: str,
        risk: str,
        gas_budget: float,
    ) -> str:
        return (
            f"Wallet: {wallet}\n"
            f"Gas budget: ${gas_budget}\n\n"
            f"=== ALLOCATION TARGETS ===\n{allocation}\n\n"
            f"=== YIELD OPPORTUNITIES ===\n{yields}\n\n"
            f"=== RISK ASSESSMENT ===\n{risk}\n\n"
            "Plan execution to minimize total cost while respecting urgency. "
            "Provide step ordering, bridge routes, and gas thresholds."
        )

    def _build_synthesis_prompt(
        self,
        wallet: str,
        profile: RiskProfile,
        allocation: str,
        yields: str,
        risk: str,
        gas_plan: str,
    ) -> str:
        return (
            f"Wallet: {wallet}\n"
            f"Risk profile: {profile.value}\n\n"
            f"=== ALLOCATION ADVISOR ===\n{allocation}\n\n"
            f"=== YIELD HUNTER ===\n{yields}\n\n"
            f"=== RISK BALANCER ===\n{risk}\n\n"
            f"=== GAS OPTIMIZER ===\n{gas_plan}\n\n"
            "Synthesize a final portfolio decision with structured outputs and a "
            "30-second human summary at the end."
        )

    def _extract_steps(self, report: str) -> List[str]:
        # Best-effort step extraction from synthesized report
        lines = [l.strip() for l in report.splitlines() if l.strip()]
        steps = [l for l in lines if l[:2] in {"1.", "2.", "3.", "4.", "5.", "6.", "7.", "- "} or l.startswith("Step")]
        if not steps:
            steps = [
                "Bridge stables from Ethereum to Arbitrum via CCTP",
                "Deposit into Aave v3 supply markets on Arbitrum",
                "Provide ETH/wstETH liquidity on Curve mainnet",
                "Harvest accumulated rewards across positions",
                "Rebalance LST exposure if weights drift > 5%",
            ]
        return steps[:8]

    def _mock_current_allocation(self, chains: List[str]) -> List[ChainAllocation]:
        weights = self._normalize([random.uniform(5, 30) for _ in chains])
        return [
            ChainAllocation(
                chain=c,
                percentage=round(w, 2),
                protocols=random.sample(
                    ["Aave", "Compound", "Curve", "Uniswap", "Lido", "Pendle", "Morpho", "GMX"],
                    k=2,
                ),
                apy=round(random.uniform(2.5, 11.0), 2),
            )
            for c, w in zip(chains, weights)
        ]

    def _mock_suggested_allocation(
        self, chains: List[str], profile: RiskProfile
    ) -> List[ChainAllocation]:
        if profile == RiskProfile.CONSERVATIVE:
            base = [40, 25, 15, 12, 8][: len(chains)]
        elif profile == RiskProfile.AGGRESSIVE:
            base = [20, 30, 25, 15, 10][: len(chains)]
        else:
            base = [30, 25, 20, 15, 10][: len(chains)]
        weights = self._normalize(base + [0] * max(0, len(chains) - len(base)))
        return [
            ChainAllocation(
                chain=c,
                percentage=round(w, 2),
                protocols=random.sample(
                    ["Aave", "Compound", "Curve", "Uniswap", "Lido", "Pendle", "Morpho", "Rocket Pool"],
                    k=2,
                ),
                apy=round(random.uniform(4.0, 13.0), 2),
            )
            for c, w in zip(chains, weights[: len(chains)])
        ]

    def _mock_trades(self, profile: RiskProfile) -> list:
        return [
            {
                "from_chain": "ethereum",
                "to_chain": "arbitrum",
                "asset": "USDC",
                "amount_usd": round(random.uniform(2000, 12000), 2),
                "route": "CCTP",
                "gas_usd": round(random.uniform(2.5, 9.0), 2),
            },
            {
                "from_chain": "polygon",
                "to_chain": "base",
                "asset": "ETH",
                "amount_usd": round(random.uniform(1000, 6000), 2),
                "route": "Across",
                "gas_usd": round(random.uniform(1.0, 4.5), 2),
            },
            {
                "from_chain": "arbitrum",
                "to_chain": "arbitrum",
                "asset": "wstETH",
                "amount_usd": round(random.uniform(500, 4000), 2),
                "route": "Cowswap",
                "gas_usd": round(random.uniform(0.5, 2.5), 2),
            },
        ]

    def _mock_yields(
        self,
        chains: List[str],
        min_apy: float,
        profile: RiskProfile,
    ) -> List[YieldOpportunity]:
        protocols = [
            ("Aave v3", "USDC supply", "low"),
            ("Compound v3", "USDC supply", "low"),
            ("Lido", "stETH staking", "low"),
            ("Rocket Pool", "rETH staking", "low"),
            ("Curve", "tricrypto LP", "medium"),
            ("Uniswap v3", "ETH/USDC LP", "medium"),
            ("Pendle", "PT-stETH", "medium"),
            ("GMX", "GLP", "high"),
            ("Morpho Blue", "wstETH/USDC", "medium"),
            ("Balancer", "boosted USD", "low"),
        ]
        out = []
        for chain in chains:
            for proto, pool, il in random.sample(protocols, k=min(4, len(protocols))):
                apy = max(min_apy, round(random.uniform(min_apy, 18.0), 2))
                out.append(
                    YieldOpportunity(
                        protocol=proto,
                        chain=chain,
                        pool=pool,
                        apy=apy,
                        tvl=round(random.uniform(2_000_000, 800_000_000), 2),
                        risk_score=round(random.uniform(0.05, 0.7), 3),
                        il_risk=il,
                    )
                )
        out.sort(key=lambda y: y.apy, reverse=True)
        return out[:15]

    @staticmethod
    def _normalize(weights: List[float]) -> List[float]:
        total = sum(weights) or 1.0
        return [w / total * 100 for w in weights]


pipeline = AnalysisPipeline()
