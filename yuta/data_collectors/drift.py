from .base import BaseCollector, MarketSnapshot, TOKEN_ADDRESSES

class DriftCollector(BaseCollector):
    async def collect(self, symbol: str) -> MarketSnapshot:
        address = TOKEN_ADDRESSES[symbol]
        items = await self._fetch_ohlcv(address)
        price = await self._fetch_price(address)
        return self._build_snapshot(symbol, "drift", items, price)
