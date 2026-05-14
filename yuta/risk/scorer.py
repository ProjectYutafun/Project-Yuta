from dataclasses import dataclass
from yuta.reasoning.analyzer import YutaAnalysis

@dataclass
class RiskAssessment:
    risk_level: str
    position_size_pct: float
    stop_loss_pct: float
    take_profit_pct: float
    max_leverage: int

_CONVICTION_PARAMS = {
    "STRONG":   {"risk_level": "LOW",  "position_size_pct": 3.0, "stop_loss_pct": 2.0, "take_profit_pct": 6.0, "max_leverage": 5},
    "MODERATE": {"risk_level": "MED",  "position_size_pct": 1.5, "stop_loss_pct": 3.0, "take_profit_pct": 5.0, "max_leverage": 3},
    "WEAK":     {"risk_level": "HIGH", "position_size_pct": 0.5, "stop_loss_pct": 5.0, "take_profit_pct": 4.0, "max_leverage": 2},
}

_WAIT_ASSESSMENT = RiskAssessment(risk_level="HIGH", position_size_pct=0.0,
    stop_loss_pct=0.0, take_profit_pct=0.0, max_leverage=1)

class RiskScorer:
    def score(self, analysis: YutaAnalysis) -> RiskAssessment:
        if analysis.direction == "WAIT":
            return _WAIT_ASSESSMENT
        return RiskAssessment(**_CONVICTION_PARAMS[analysis.conviction])
