from telegram import Bot
from yuta.data_collectors.base import MarketSnapshot
from yuta.reasoning.analyzer import YutaAnalysis
from yuta.risk.scorer import RiskAssessment

DIRECTION_EMOJI = {"LONG": "🟢", "SHORT": "🔴", "WAIT": "🟡"}
RISK_EMOJI = {"LOW": "🔵", "MED": "🟠", "HIGH": "🔴"}

class TelegramPublisher:
    def __init__(self, token: str, chat_id: str):
        self._token = token
        self._chat_id = chat_id

    def format(self, snap: MarketSnapshot, analysis: YutaAnalysis, risk: RiskAssessment) -> str:
        d_emoji = DIRECTION_EMOJI[analysis.direction]
        r_emoji = RISK_EMOJI[risk.risk_level]
        anomaly_line = f"Anomaly: `{analysis.anomaly_type}`\n" if analysis.anomaly_type else ""
        size_line = (f"Size: `{risk.position_size_pct}%` | SL: `{risk.stop_loss_pct}%` | TP: `{risk.take_profit_pct}%` | Lev: `{risk.max_leverage}x`\n"
            if analysis.direction != "WAIT" else "")
        return (
            f"*YUTA SIGNAL*\n"
            f"{d_emoji} `{analysis.direction}` — {snap.symbol}\n"
            f"DEX: `{snap.source.upper()}`\n"
            f"Price: `${snap.price:,.2f}` | 1h: `{snap.price_change_1h * 100:+.2f}%`\n"
            f"Funding: `{snap.funding_rate * 100:+.4f}%`\n"
            f"{anomaly_line}"
            f"{r_emoji} Risk: `{risk.risk_level}` | Conviction: `{analysis.conviction}`\n"
            f"{size_line}"
            f"\n_{analysis.reasoning}_"
        )

    async def send(self, snap: MarketSnapshot, analysis: YutaAnalysis, risk: RiskAssessment) -> None:
        bot = Bot(token=self._token)
        await bot.send_message(chat_id=self._chat_id, text=self.format(snap, analysis, risk), parse_mode="Markdown")
