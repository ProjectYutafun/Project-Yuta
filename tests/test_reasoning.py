import pytest
from unittest.mock import MagicMock, patch
from yuta.data_collectors.base import MarketSnapshot
from yuta.reasoning.analyzer import YutaAnalyzer, YutaAnalysis

def make_snapshot(price=151.5, funding=0.002, vol_24h=5_000_000):
    closes = [150.0 + i * 0.1 for i in range(30)]
    return MarketSnapshot(symbol="SOL-PERP", source="jupiter", price=price,
        closes=closes, volumes=[1000.0]*30, funding_rate=funding,
        open_interest=10_000_000.0, volume_24h=vol_24h, price_change_1h=0.02)

def test_analysis_result_fields():
    snap = make_snapshot()
    with patch("yuta.reasoning.analyzer.anthropic.Anthropic") as mock_cls:
        mock_client = MagicMock()
        mock_cls.return_value = mock_client
        mock_client.messages.create.return_value = MagicMock(
            content=[MagicMock(text='{"direction":"LONG","conviction":"MODERATE","anomaly_type":"funding_spike","reasoning":"Funding rate elevated. Price holding above EMA. Long bias confirmed."}')])
        analyzer = YutaAnalyzer(api_key="test", funding_threshold=0.001, volume_threshold=2.0)
        result = analyzer.analyze(snap)
    assert isinstance(result, YutaAnalysis)
    assert result.direction in ("LONG", "SHORT", "WAIT")
    assert result.conviction in ("WEAK", "MODERATE", "STRONG")
    assert result.anomaly_detected is True
    assert result.anomaly_type == "funding_spike"
    assert len(result.reasoning) > 0

def test_no_anomaly_when_below_thresholds():
    snap = make_snapshot(funding=0.0001, vol_24h=100_000)
    with patch("yuta.reasoning.analyzer.anthropic.Anthropic") as mock_cls:
        mock_client = MagicMock()
        mock_cls.return_value = mock_client
        mock_client.messages.create.return_value = MagicMock(
            content=[MagicMock(text='{"direction":"WAIT","conviction":"WEAK","anomaly_type":null,"reasoning":"No significant anomaly detected."}')])
        analyzer = YutaAnalyzer(api_key="test", funding_threshold=0.001, volume_threshold=2.0)
        result = analyzer.analyze(snap)
    assert result.direction == "WAIT"
    assert result.anomaly_detected is False

def test_detect_funding_spike():
    from yuta.reasoning.analyzer import detect_anomaly
    snap = make_snapshot(funding=0.005)
    anomaly = detect_anomaly(snap, funding_threshold=0.001, volume_threshold=2.0)
    assert anomaly == "funding_spike"

def test_detect_no_anomaly():
    from yuta.reasoning.analyzer import detect_anomaly
    snap = make_snapshot(funding=0.0001, vol_24h=50_000)
    anomaly = detect_anomaly(snap, funding_threshold=0.001, volume_threshold=2.0)
    assert anomaly is None
