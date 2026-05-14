import pytest
from unittest.mock import AsyncMock, patch
from yuta.data_collectors.base import MarketSnapshot
from yuta.data_collectors.jupiter import JupiterCollector
from yuta.data_collectors.drift import DriftCollector
from yuta.data_collectors.zeta import ZetaCollector

MOCK_OHLCV = {
    "data": {
        "items": [
            {"unixTime": 1715000000 + i * 60, "o": 150.0 + i, "h": 152.0 + i,
             "l": 149.0 + i, "c": 151.0 + i, "v": 1000.0 + i * 10}
            for i in range(30)
        ]
    }
}
MOCK_PRICE = {"data": {"value": 151.5}}

@pytest.fixture
def mock_client():
    with patch("yuta.data_collectors.base.httpx.AsyncClient") as mock:
        client = AsyncMock()
        mock.return_value.__aenter__ = AsyncMock(return_value=client)
        mock.return_value.__aexit__ = AsyncMock(return_value=False)
        yield client

@pytest.mark.asyncio
async def test_jupiter_collector_returns_snapshot(mock_client):
    mock_client.get.side_effect = [
        AsyncMock(json=AsyncMock(return_value=MOCK_OHLCV), raise_for_status=AsyncMock()),
        AsyncMock(json=AsyncMock(return_value=MOCK_PRICE), raise_for_status=AsyncMock()),
    ]
    collector = JupiterCollector(api_key="test")
    snap = await collector.collect("SOL-PERP")
    assert isinstance(snap, MarketSnapshot)
    assert snap.source == "jupiter"
    assert snap.symbol == "SOL-PERP"
    assert snap.price > 0
    assert len(snap.closes) == 30
    assert snap.funding_rate is not None
    assert snap.volume_24h > 0

@pytest.mark.asyncio
async def test_drift_collector_returns_snapshot(mock_client):
    mock_client.get.side_effect = [
        AsyncMock(json=AsyncMock(return_value=MOCK_OHLCV), raise_for_status=AsyncMock()),
        AsyncMock(json=AsyncMock(return_value=MOCK_PRICE), raise_for_status=AsyncMock()),
    ]
    collector = DriftCollector(api_key="test")
    snap = await collector.collect("SOL-PERP")
    assert snap.source == "drift"

@pytest.mark.asyncio
async def test_zeta_collector_returns_snapshot(mock_client):
    mock_client.get.side_effect = [
        AsyncMock(json=AsyncMock(return_value=MOCK_OHLCV), raise_for_status=AsyncMock()),
        AsyncMock(json=AsyncMock(return_value=MOCK_PRICE), raise_for_status=AsyncMock()),
    ]
    collector = ZetaCollector(api_key="test")
    snap = await collector.collect("SOL-PERP")
    assert snap.source == "zeta"

def test_funding_rate_computed_from_price_deviation():
    from yuta.data_collectors.base import compute_synthetic_funding
    closes = [100.0 + i for i in range(30)]
    rate = compute_synthetic_funding(closes)
    assert isinstance(rate, float)
