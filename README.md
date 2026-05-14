# PROJECT YUTA

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Solana](https://img.shields.io/badge/chain-Solana-9945FF.svg)](https://solana.com)
[![CI](https://github.com/nujar00t/yuta/actions/workflows/ci.yml/badge.svg)](https://github.com/nujar00t/yuta/actions)

> **YUTA doesn't react to price. He reads its cursed energy.**
>
> An autonomous AI agent built for Solana perpetual markets.
> When funding rates spike, open interest diverges, or volume breaks structure —
> YUTA activates. Not before. Not after. Exactly when it matters.
>
> Overwhelming power. Absolute precision. Zero wasted moves.

---

## What It Does

PROJECT YUTA is an event-driven AI agent for Solana perpetuals. It monitors **Jupiter Perps**, **Drift**, and **Zeta** for market anomalies — funding rate spikes, volume breakouts, OI divergence — then sends the full market context to **Claude Sonnet** for multi-step chain-of-thought analysis.

Output: **LONG / SHORT / WAIT** with conviction level, position size recommendation, stop-loss, take-profit, and max leverage — all driven by Claude's reasoning, not a static ruleset.

---

## Architecture

```
Birdeye OHLCV API
       │
data_collectors/   ← Jupiter · Drift · Zeta
       │
  reasoning/       ← anomaly detection → Claude Sonnet chain-of-thought
       │
   risk/           ← position size · SL · TP · max leverage
       │
publishers/        ← Rich CLI · Telegram
```

---

## What Makes It Different

| | Standard Signal Bot | YUTA |
|---|---|---|
| Analysis | Static indicators | Claude Sonnet multi-step reasoning |
| Trigger | Every N minutes | Anomaly-driven (only when market shows edge) |
| Output | LONG/SHORT | Signal + size + SL/TP + risk level |
| Coverage | One DEX | Jupiter · Drift · Zeta |

---

## Installation

```bash
pip install yuta
```

Or from source:

```bash
git clone https://github.com/nujar00t/yuta
cd yuta
pip install -e .
```

---

## Configuration

```bash
cp .env.example .env
```

Edit `.env`:

```env
BIRDEYE_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
TELEGRAM_BOT_TOKEN=your_token_here  # optional
TELEGRAM_CHAT_ID=your_chat_id_here  # optional
POLL_INTERVAL=300
ANOMALY_THRESHOLD_FUNDING=0.001
ANOMALY_THRESHOLD_VOLUME=2.0
```

---

## Usage

```bash
# Run continuous anomaly scan
yuta

# Run a single scan and exit
yuta --once

# Show version
yuta --version
```

**Example output:**

```
╭──────────────── YUTA SIGNAL ─────────────────╮
│ SOL-PERP via JUPITER                          │
│ Direction: ▲ LONG  Conviction: STRONG         │
│ Price: $151.50  1h: +1.50%                    │
│ Funding: +0.2000%  OI: $8,000,000             │
│ Risk: LOW  Size: 3.0%  SL: 2.0%  TP: 6.0%  Lev: 5x │
│ Anomaly: funding_spike                        │
│                                               │
│ Funding rate elevated. Trend bullish.         │
│ Entry confirmed with strong conviction.       │
╰───────────────────────────────────────────────╯
```

---

## Supported Markets

| Symbol    | Jupiter | Drift | Zeta |
|-----------|---------|-------|------|
| SOL-PERP  | ✓       | ✓     | ✓    |
| BTC-PERP  | ✓       | ✓     | ✓    |
| ETH-PERP  | ✓       | ✓     | ✓    |

---

## Development

```bash
pip install -e ".[dev]"
pytest
```

---

## License

MIT © [nujar00t](https://github.com/nujar00t)
