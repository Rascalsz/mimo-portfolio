# 🚀 mimo-portfolio

**AI-Powered Cross-Chain Portfolio Optimizer & Auto-Rebalancer** — Multi-agent pipeline using Xiaomi MiMo v2.5 Pro

![MiMo v2.5 Pro](https://img.shields.io/badge/AI-MiMo%20v2.5-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Tokens](https://img.shields.io/badge/daily%20tokens-8M%2B-orange)
![Python](https://img.shields.io/badge/python-3.10+-3776ab)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688)
![Chains](https://img.shields.io/badge/chains-8-blueviolet)

## Overview

mimo-portfolio is a production-grade cross-chain DeFi portfolio optimizer that uses **5 specialized AI agents** to deliver optimal capital allocation, yield discovery, risk management, gas-optimised execution, and performance attribution — all powered by Xiaomi MiMo's reasoning models.

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                        mimo-portfolio                                  │
├────────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  ┌──────────────────┐  ┌──────────────┐  ┌──────────────────┐        │
│  │ AllocationAdvisor │  │  YieldHunter  │  │  RiskBalancer    │        │
│  │    (Agent 1)      │  │  (Agent 2)    │  │  (Agent 3)       │        │
│  └────────┬─────────┘  └──────┬───────┘  └────────┬─────────┘        │
│           │                   │                    │                   │
│           └───────────────────┼────────────────────┘                   │
│                               │                                        │
│                        ┌──────▼───────┐                                │
│                        │ GasOptimizer  │                                │
│                        │  (Agent 4)    │                                │
│                        └──────┬───────┘                                │
│                               │                                        │
│                        ┌──────▼──────────────────┐                     │
│                        │ PerformanceAnalyzer      │                     │
│                        │  (Agent 5 — Synthesizer) │                     │
│                        └─────────────────────────┘                     │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │              Xiaomi MiMo API (OpenAI-compatible)                  │  │
│  │          Token Tracking & Budget Management (8M+/day)            │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  Supported Chains: ETH · Arbitrum · Optimism · Polygon · Base    │  │
│  │                    Avalanche · BNB · Solana                       │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

## 🔥 Why It Consumes Millions of Tokens Daily

### 1. Multi-Agent Architecture
Every optimization request runs **5 specialized agents** that each process full portfolio context:

| Agent | Role | Tokens per call |
|-------|------|-----------------|
| AllocationAdvisor | Cross-chain weight optimization, Kelly sizing, efficient frontier | ~800-2000 |
| YieldHunter | Scan 30+ protocols × 8 chains for risk-adjusted yields | ~1000-2500 |
| RiskBalancer | VaR, correlations, stress testing, concentration limits | ~900-2200 |
| GasOptimizer | Bridge routing, gas forecasting, MEV protection | ~700-1800 |
| PerformanceAnalyzer | Synthesis, attribution, final allocation report | ~1200-3000 |

### 2. Continuous Monitoring
Portfolio rebalances run **every 60 minutes** across 8 chains. Each cycle fires all 5 agents with fresh market context.

### 3. Deep Context Windows
Each agent processes 30-day rolling on-chain data — wallet balances, LP positions, yield accruals, gas history — requiring large context windows and multi-turn reasoning.

### 4. Cross-Chain Correlation
The system correlates signals across chains — a whale exiting Arbitrum while depositing into Optimism triggers cross-analysis consuming additional tokens.

### 5. Structured Reports
Every optimization produces structured JSON outputs, allocation percentages, execution plans, and plain-English summaries.

### Token Consumption Estimates

| Scenario | Chains | Agents | Frequency | Tokens/Day |
|----------|--------|--------|-----------|------------|
| Single wallet | 4 | 5 | hourly | ~250K |
| Multi-wallet | 6 | 5 | 15min | ~3M |
| Full coverage | 8 | 5 | 15min | ~8M |
| With chat + alerts | 8 | 5+chat | continuous | ~12M+ |

## 🚀 Quick Start

### Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Add your MiMo API key
uvicorn app.main:app --reload --port 8000
```

### Frontend (Static)

```bash
cd frontend
python -m http.server 3000
# Or deploy to Netlify
```

### Environment Variables

```env
MIMO_API_KEY=your_mimo_api_key
MIMO_BASE_URL=https://api.xiaomimimo.com/v1
MIMO_MODEL=mimo-v2.5-pro
MAX_DAILY_TOKENS=12000000
ALERT_THRESHOLD=0.75
SUPPORTED_CHAINS=ethereum,arbitrum,optimism,polygon,base,avalanche,bnb,solana
REBALANCE_INTERVAL_MINUTES=60
DEFAULT_RISK_PROFILE=balanced
GAS_PRICE_ALERT_GWEI=80
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/health` | API health with budget status |
| GET | `/api/portfolio/{wallet}` | Current cross-chain allocation |
| POST | `/api/optimize` | Run 5-agent optimization pipeline |
| POST | `/api/rebalance` | Generate rebalance execution plan |
| POST | `/api/yields` | Hunt best risk-adjusted yields |
| POST | `/api/performance` | Risk-adjusted performance attribution |
| GET | `/api/chains` | Supported chains list |
| GET | `/api/stats` | Token usage statistics |
| GET | `/api/stats/history` | Usage history (7 days) |

## 🤖 Multi-Agent Breakdown

### AllocationAdvisor
Applies Modern Portfolio Theory to DeFi. Computes efficient frontier across chains, uses Kelly criterion for sizing, enforces concentration limits, and considers cross-chain TVL maturity and ecosystem risk.

### YieldHunter
Scans lending (Aave, Compound, Morpho), staking (Lido, Rocket Pool, Jito), DEX LPs (Uniswap, Curve, Balancer), Pendle PT/YT trades, and cross-chain stablecoin farms. Adjusts headline APY for sustainability, IL risk, and contract risk.

### RiskBalancer
Computes portfolio VaR (95% / 99%), stress tests under multiple scenarios (March 2020, May 2022, etc.), evaluates single-point-of-failure concentration, stablecoin de-peg exposure, and liquidation cascade risk.

### GasOptimizer
Plans execution to minimize cost — bridge route comparison (CCTP, Across, LayerZero), aggregator selection (1inch, Cowswap), gas price forecasting, MEV protection, and trade batching.

### PerformanceAnalyzer
Synthesises all four agents into a final decision: allocation percentages, expected APY (gross and net), Sharpe ratio, max drawdown, chain attribution, and a 30-second plain-English summary.

## 🛠️ Tech Stack

- **AI Model**: Xiaomi MiMo v2.5 Pro (OpenAI-compatible API)
- **Backend**: Python 3.10+, FastAPI, Pydantic, OpenAI SDK
- **Frontend**: Vanilla JS, CSS3, dark theme, responsive
- **API Protocol**: OpenAI-compatible chat completions
- **Token Management**: Real-time tracking, daily budget enforcement, per-agent/per-chain breakdown

## 📊 Daily Token Budget

mimo-portfolio is designed to consume **8-12 million tokens daily** through:

1. **Continuous portfolio monitoring** — 8 chains every 15 minutes
2. **5-agent deep optimization** — each with 30-day context windows
3. **Cross-chain correlation** — detecting systemic risks across ecosystems
4. **Execution planning** — gas-optimised bridge and swap routing
5. **Interactive Q&A** — portfolio risk consultations

## License

MIT
