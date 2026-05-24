import re
from typing import List


def validate_wallet(address: str) -> bool:
    """Validate Ethereum-style wallet address."""
    return bool(re.match(r"^0x[a-fA-F0-9]{40}$", address))


def validate_solana_wallet(address: str) -> bool:
    """Validate Solana base58 wallet address."""
    return bool(re.match(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", address))


def normalize_chain(chain: str) -> str:
    """Normalize chain name to canonical form."""
    chain_map = {
        "eth": "ethereum",
        "mainnet": "ethereum",
        "bsc": "bnb",
        "binance": "bnb",
        "arb": "arbitrum",
        "op": "optimism",
        "poly": "polygon",
        "matic": "polygon",
        "avax": "avalanche",
        "ftm": "fantom",
        "sol": "solana",
        "base": "base",
    }
    return chain_map.get(chain.lower(), chain.lower())


def parse_allocation(text: str) -> List[dict]:
    """Best-effort parser that extracts 'CHAIN: PCT%' style allocations from agent output."""
    out = []
    for line in text.splitlines():
        m = re.match(r"\s*[-*\d.]*\s*([A-Za-z]+)\s*[:=]\s*([\d.]+)\s*%", line)
        if m:
            out.append({"chain": normalize_chain(m.group(1)), "percentage": float(m.group(2))})
    return out


def estimate_tokens(text: str) -> int:
    """Rough token count estimation."""
    return len(text) // 4


def gas_to_usd(gas_units: int, gas_price_gwei: float, eth_price_usd: float) -> float:
    """Convert gas units + gwei price to USD cost."""
    return (gas_units * gas_price_gwei * 1e-9) * eth_price_usd


CHAIN_GAS_TOKEN = {
    "ethereum": "ETH",
    "arbitrum": "ETH",
    "optimism": "ETH",
    "base": "ETH",
    "polygon": "MATIC",
    "bnb": "BNB",
    "avalanche": "AVAX",
    "fantom": "FTM",
    "solana": "SOL",
}
