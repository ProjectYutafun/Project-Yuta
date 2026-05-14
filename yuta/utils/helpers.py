import time

def fmt_price(price: float) -> str:
    return f"${price:,.2f}"

def fmt_pct(pct: float) -> str:
    sign = "+" if pct >= 0 else ""
    return f"{sign}{pct * 100:.2f}%"

def ts_now() -> int:
    return int(time.time())
