from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import httpx
import pandas as pd
import ta

@dataclass
class MarketSnapshot:
    symbol: str
    source: str
    price: float
    closes: list[float]
    volumes: list[float]
    funding_rate: float
    open_interest: float
    volume_24h: float
    price_change_1h: float
    timestamps: list[int] = field(default_factory=list)

TOKEN_ADDRESSES = {
    "SOL-PERP": "So11111111111111111111111111111111111111112",
    "BTC-PERP": "9n4nbM75f5Ui33ZbPYXn59EwSgE8CGsHtAeTH5YFeJ9E",
    "ETH-PERP": "7vfCXTUXx5WJV5JADk17DUJ4ksgau7utNKj4b963voxs",
}
BIRDEYE_BASE = "https://public-api.birdeye.so"

def compute_synthetic_funding(closes: list[float], window: int = 20) -> float:
    if len(closes) < window:
        return 0.0
    s = pd.Series(closes)
    ema = ta.trend.EMAIndicator(s, window=window).ema_indicator().iloc[-1]
    last = closes[-1]
    deviation = (last - ema) / ema
    return float(deviation * 0.01)

def compute_open_interest_proxy(volumes: list[float]) -> float:
    return float(sum(volumes[-8:])) if len(volumes) >= 8 else float(sum(volumes))

class BaseCollector(ABC):
    def __init__(self, api_key: str):
        self._api_key = api_key
        self._headers = {"X-API-KEY": api_key, "x-chain": "solana"}

    async def _fetch_ohlcv(self, address: str, limit: int = 50) -> list[dict]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{BIRDEYE_BASE}/defi/ohlcv",
                headers=self._headers,
                params={"address": address, "type": "15m", "limit": limit},
            )
            await resp.raise_for_status()
            data = await resp.json()
            return data["data"]["items"]

    async def _fetch_price(self, address: str) -> float:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{BIRDEYE_BASE}/defi/price",
                headers=self._headers,
                params={"address": address},
            )
            await resp.raise_for_status()
            data = await resp.json()
            return data["data"]["value"]

    def _build_snapshot(self, symbol: str, source: str, items: list[dict], price: float) -> MarketSnapshot:
        timestamps = [item["unixTime"] for item in items]
        closes = [item["c"] for item in items]
        volumes = [item["v"] for item in items]
        price_change_1h = ((closes[-1] - closes[-4]) / closes[-4]) if len(closes) >= 4 else 0.0
        volume_24h = sum(volumes[-96:]) if len(volumes) >= 96 else sum(volumes)
        funding_rate = compute_synthetic_funding(closes)
        open_interest = compute_open_interest_proxy(volumes)
        return MarketSnapshot(
            symbol=symbol, source=source, price=price,
            closes=closes, volumes=volumes,
            funding_rate=funding_rate, open_interest=open_interest,
            volume_24h=volume_24h, price_change_1h=price_change_1h,
            timestamps=timestamps,
        )

    @abstractmethod
    async def collect(self, symbol: str) -> MarketSnapshot:
        ...
