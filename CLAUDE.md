# Project Yuta — CLAUDE.md

## Project
Yuta is a Solana perpetuals AI agent. Python 3.11+, event-driven anomaly detection.

## Character
YUTA — overwhelmingly powerful, calm but decisive. JJK Yuta Okkotsu vibes.
Cursed energy = market inefficiency. He only moves when it's worth moving.

## Architecture
data_collectors/ → reasoning/ → risk/ → publishers/
All layers communicate via typed dataclasses. No raw dicts between layers.

## Key modules
- `yuta/utils/config.py` — all config via get_config()
- `yuta/agent.py` — orchestrator, anomaly detection loop
- `yuta/reasoning/analyzer.py` — Claude Sonnet multi-step market analysis
- `yuta/risk/scorer.py` — position sizing and risk level

## Data flow
MarketSnapshot → YutaAnalysis → RiskAssessment → publishers

## Environment
- `BIRDEYE_API_KEY` — OHLCV + price data
- `ANTHROPIC_API_KEY` — Claude Sonnet reasoning
- `TELEGRAM_BOT_TOKEN` — optional Telegram publisher
- `TELEGRAM_CHAT_ID` — optional target chat
- `POLL_INTERVAL` — seconds between scans (default 300)
- `ANOMALY_THRESHOLD_FUNDING` — funding rate spike threshold (default 0.001)
- `ANOMALY_THRESHOLD_VOLUME` — volume multiplier for breakout (default 2.0)

## Testing
pytest, no real API calls in tests — use mocks/fixtures.
