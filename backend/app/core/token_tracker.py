import time
from datetime import datetime, timedelta
from typing import Dict, List
from dataclasses import dataclass, field


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    timestamp: float = field(default_factory=time.time)
    agent: str = ""
    chain: str = ""
    operation: str = ""


class TokenTracker:
    def __init__(self, daily_limit: int = 12_000_000):
        self.daily_limit = daily_limit
        self.usage_log: List[TokenUsage] = []
        self.agent_totals: Dict[str, int] = {}
        self.chain_totals: Dict[str, int] = {}
        self.operation_totals: Dict[str, int] = {}

    def record(self, usage: TokenUsage):
        self.usage_log.append(usage)
        self.agent_totals[usage.agent] = (
            self.agent_totals.get(usage.agent, 0) + usage.total_tokens
        )
        self.chain_totals[usage.chain] = (
            self.chain_totals.get(usage.chain, 0) + usage.total_tokens
        )
        self.operation_totals[usage.operation] = (
            self.operation_totals.get(usage.operation, 0) + usage.total_tokens
        )

    @property
    def today_total(self) -> int:
        today_start = datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        ).timestamp()
        return sum(
            u.total_tokens for u in self.usage_log if u.timestamp >= today_start
        )

    @property
    def remaining_budget(self) -> int:
        return max(0, self.daily_limit - self.today_total)

    @property
    def budget_exhausted(self) -> bool:
        return self.today_total >= self.daily_limit

    def get_stats(self) -> dict:
        return {
            "today_total": self.today_total,
            "daily_limit": self.daily_limit,
            "remaining": self.remaining_budget,
            "utilization_pct": round(self.today_total / self.daily_limit * 100, 2),
            "by_agent": dict(self.agent_totals),
            "by_chain": dict(self.chain_totals),
            "by_operation": dict(self.operation_totals),
            "total_requests": len(self.usage_log),
        }

    def get_history(self, days: int = 7) -> List[dict]:
        history = []
        for i in range(days):
            day = datetime.now() - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
            day_end = day_start + 86400
            day_total = sum(
                u.total_tokens
                for u in self.usage_log
                if day_start <= u.timestamp < day_end
            )
            history.append({
                "date": day.strftime("%Y-%m-%d"),
                "tokens": day_total,
            })
        return history


tracker = TokenTracker()
