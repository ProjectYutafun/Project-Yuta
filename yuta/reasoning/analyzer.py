import json
from dataclasses import dataclass
import anthropic
from yuta.data_collectors.base import MarketSnapshot

@dataclass
class YutaAnalysis:
    direction: str
    conviction: str
    anomaly_detected: bool
    anomaly_type: str | None
    reasoning: str

YUTA_SYSTEM = (
    "You are YUTA — an autonomous AI agent with overwhelming analytical power. "
    "You read the cursed energy of Solana perpetual markets. "
    "Market inefficiency is your domain. You only activate when something is worth acting on. "
    "Think step by step. Be precise. Never hedge unnecessarily. "
    "Respond ONLY with valid JSON matching this exact schema: "
    '{"direction": "LONG"|"SHORT"|"WAIT", "conviction": "WEAK"|"MODERATE"|"STRONG", '
    '"anomaly_type": string|null, "reasoning": string}'
)

def detect_anomaly(snap: MarketSnapshot, funding_threshold: float, volume_threshold: float) -> str | None:
    if abs(snap.funding_rate) > funding_threshold:
        return "funding_spike"
    avg_volume = snap.volume_24h / 96 if snap.volume_24h > 0 else 0
    recent_volume = snap.volumes[-1] if snap.volumes else 0
    if avg_volume > 0 and recent_volume > avg_volume * volume_threshold:
        return "volume_breakout"
    return None

class YutaAnalyzer:
    def __init__(self, api_key: str, funding_threshold: float, volume_threshold: float):
        self._client = anthropic.Anthropic(api_key=api_key)
        self._funding_threshold = funding_threshold
        self._volume_threshold = volume_threshold

    def _build_prompt(self, snap: MarketSnapshot, anomaly: str | None) -> str:
        return (
            f"Market: {snap.symbol} on {snap.source.upper()}\n"
            f"Price: ${snap.price:,.2f} | 1h change: {snap.price_change_1h * 100:+.2f}%\n"
            f"Synthetic funding rate: {snap.funding_rate * 100:+.4f}%\n"
            f"Open interest proxy: ${snap.open_interest:,.0f}\n"
            f"24h volume: ${snap.volume_24h:,.0f}\n"
            f"Anomaly detected: {anomaly or 'none'}\n\n"
            f"Analyze this market. Think step by step. Output JSON only."
        )

    def analyze(self, snap: MarketSnapshot) -> YutaAnalysis:
        anomaly = detect_anomaly(snap, self._funding_threshold, self._volume_threshold)
        prompt = self._build_prompt(snap, anomaly)
        response = self._client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            system=YUTA_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text.strip()
        data = json.loads(raw)
        return YutaAnalysis(
            direction=data["direction"],
            conviction=data["conviction"],
            anomaly_detected=anomaly is not None,
            anomaly_type=data.get("anomaly_type"),
            reasoning=data["reasoning"],
        )
