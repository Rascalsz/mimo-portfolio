import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    MIMO_API_KEY: str = os.getenv("MIMO_API_KEY", "")
    MIMO_BASE_URL: str = os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
    MIMO_MODEL: str = os.getenv("MIMO_MODEL", "mimo-v2.5-pro")
    MAX_DAILY_TOKENS: int = int(os.getenv("MAX_DAILY_TOKENS", "12000000"))
    ALERT_THRESHOLD: float = float(os.getenv("ALERT_THRESHOLD", "0.75"))
    SUPPORTED_CHAINS: list = os.getenv(
        "SUPPORTED_CHAINS",
        "ethereum,arbitrum,optimism,polygon,base,avalanche,bnb,solana"
    ).split(",")
    REBALANCE_INTERVAL: int = int(os.getenv("REBALANCE_INTERVAL_MINUTES", "60"))
    DEFAULT_RISK_PROFILE: str = os.getenv("DEFAULT_RISK_PROFILE", "balanced")
    GAS_PRICE_ALERT_GWEI: int = int(os.getenv("GAS_PRICE_ALERT_GWEI", "80"))
    MAX_CONCURRENT_AGENTS: int = 5
    CONTEXT_WINDOW_DAYS: int = 30


settings = Settings()
