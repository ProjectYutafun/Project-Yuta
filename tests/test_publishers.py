import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from yuta.data_collectors.base import MarketSnapshot
from yuta.reasoning.analyzer import YutaAnalysis
from yuta.risk.scorer import RiskAssessment
from yuta.publishers.cli import CLIPublisher
from yuta.publishers.telegram import TelegramPublisher

def make_snapshot():
    return MarketSnapshot(symbol="SOL-PERP", source="jupiter", price=151.5,
        closes=[150.0]*30, volumes=[1000.0]*30, funding_rate=0.002,
        open_interest=8_000_000.0, volume_24h=5_000_000.0, price_change_1h=0.015)

def make_analysis(direction="LONG"):
    return YutaAnalysis(direction=direction, conviction="STRONG",
        anomaly_detected=True, anomaly_type="funding_spike",
        reasoning="Funding rate elevated. Trend bullish. Entry confirmed.")

def make_risk():
    return RiskAssessment(risk_level="LOW", position_size_pct=3.0,
        stop_loss_pct=2.0, take_profit_pct=6.0, max_leverage=5)

def test_cli_format_contains_direction():
    pub = CLIPublisher()
    text = pub.format(make_snapshot(), make_analysis("LONG"), make_risk())
    assert "LONG" in text
    assert "SOL-PERP" in text
    assert "JUPITER" in text or "jupiter" in text.lower()

def test_cli_format_short():
    pub = CLIPublisher()
    text = pub.format(make_snapshot(), make_analysis("SHORT"), make_risk())
    assert "SHORT" in text

def test_cli_format_wait():
    pub = CLIPublisher()
    wait_risk = RiskAssessment(risk_level="HIGH", position_size_pct=0.0,
        stop_loss_pct=0.0, take_profit_pct=0.0, max_leverage=1)
    text = pub.format(make_snapshot(), make_analysis("WAIT"), wait_risk)
    assert "WAIT" in text

def test_telegram_format_contains_price():
    pub = TelegramPublisher(token="test", chat_id="123")
    msg = pub.format(make_snapshot(), make_analysis(), make_risk())
    assert "$151.50" in msg
    assert "LONG" in msg
    assert "LOW" in msg

@pytest.mark.asyncio
async def test_telegram_send_calls_api():
    with patch("yuta.publishers.telegram.Bot") as mock_bot_cls:
        mock_bot = AsyncMock()
        mock_bot_cls.return_value = mock_bot
        pub = TelegramPublisher(token="fake", chat_id="123")
        await pub.send(make_snapshot(), make_analysis(), make_risk())
        mock_bot.send_message.assert_called_once()
