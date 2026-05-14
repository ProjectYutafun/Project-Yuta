import time
import pytest
from yuta.utils.cache import TTLCache
from yuta.utils.rate_limiter import TokenBucketLimiter
from yuta.utils.helpers import fmt_price, fmt_pct, ts_now

def test_cache_set_get():
    cache = TTLCache(ttl=60)
    cache.set("key", "value")
    assert cache.get("key") == "value"

def test_cache_expiry():
    cache = TTLCache(ttl=0.05)
    cache.set("key", "value")
    time.sleep(0.1)
    assert cache.get("key") is None

def test_cache_miss_returns_none():
    cache = TTLCache(ttl=60)
    assert cache.get("missing") is None

def test_rate_limiter_allows_within_rate():
    limiter = TokenBucketLimiter(rate=10, capacity=10)
    for _ in range(10):
        assert limiter.acquire() is True

def test_rate_limiter_blocks_over_rate():
    limiter = TokenBucketLimiter(rate=1, capacity=1)
    limiter.acquire()
    assert limiter.acquire() is False

def test_fmt_price():
    assert fmt_price(12345.6789) == "$12,345.68"

def test_fmt_pct():
    assert fmt_pct(0.0523) == "+5.23%"
    assert fmt_pct(-0.0523) == "-5.23%"

def test_ts_now_returns_int():
    assert isinstance(ts_now(), int)
