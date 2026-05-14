import pytest
from yuta.reasoning.analyzer import YutaAnalysis
from yuta.risk.scorer import RiskScorer, RiskAssessment

def make_analysis(direction: str, conviction: str, anomaly: bool = True) -> YutaAnalysis:
    return YutaAnalysis(direction=direction, conviction=conviction,
        anomaly_detected=anomaly, anomaly_type="funding_spike" if anomaly else None,
        reasoning="Step 1: Funding elevated. Step 2: Trend bullish. Entry confirmed.")

def test_strong_conviction_long_gives_low_risk():
    scorer = RiskScorer()
    result = scorer.score(make_analysis("LONG", "STRONG"))
    assert isinstance(result, RiskAssessment)
    assert result.risk_level == "LOW"
    assert result.position_size_pct > 0
    assert result.stop_loss_pct > 0
    assert result.take_profit_pct > 0
    assert result.max_leverage >= 1

def test_weak_conviction_gives_high_risk():
    scorer = RiskScorer()
    result = scorer.score(make_analysis("SHORT", "WEAK"))
    assert result.risk_level == "HIGH"
    assert result.position_size_pct <= 1.0

def test_wait_direction_gives_zero_position():
    scorer = RiskScorer()
    result = scorer.score(make_analysis("WAIT", "WEAK", anomaly=False))
    assert result.position_size_pct == 0.0
    assert result.max_leverage == 1

def test_moderate_conviction_gives_medium_risk():
    scorer = RiskScorer()
    result = scorer.score(make_analysis("LONG", "MODERATE"))
    assert result.risk_level == "MED"
