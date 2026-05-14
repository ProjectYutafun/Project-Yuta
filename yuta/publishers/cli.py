from rich.console import Console
from rich.panel import Panel
from yuta.data_collectors.base import MarketSnapshot
from yuta.reasoning.analyzer import YutaAnalysis
from yuta.risk.scorer import RiskAssessment

console = Console()
DIRECTION_COLORS = {"LONG": "green", "SHORT": "red", "WAIT": "yellow"}
DIRECTION_LABELS = {"LONG": "▲ LONG", "SHORT": "▼ SHORT", "WAIT": "◆ WAIT"}
RISK_COLORS = {"LOW": "green", "MED": "yellow", "HIGH": "red"}

class CLIPublisher:
    def format(self, snap: MarketSnapshot, analysis: YutaAnalysis, risk: RiskAssessment) -> str:
        color = DIRECTION_COLORS[analysis.direction]
        label = DIRECTION_LABELS[analysis.direction]
        risk_color = RISK_COLORS[risk.risk_level]
        lines = [
            f"[bold]{snap.symbol}[/bold] via [cyan]{snap.source.upper()}[/cyan]",
            f"Direction: [{color}]{label}[/{color}]  Conviction: [white]{analysis.conviction}[/white]",
            f"Price: [white]${snap.price:,.2f}[/white]  1h: [white]{snap.price_change_1h * 100:+.2f}%[/white]",
            f"Funding: [white]{snap.funding_rate * 100:+.4f}%[/white]  OI: [white]${snap.open_interest:,.0f}[/white]",
            f"Risk: [{risk_color}]{risk.risk_level}[/{risk_color}]  Size: [white]{risk.position_size_pct}%[/white]  SL: [white]{risk.stop_loss_pct}%[/white]  TP: [white]{risk.take_profit_pct}%[/white]  Lev: [white]{risk.max_leverage}x[/white]",
        ]
        if analysis.anomaly_type:
            lines.append(f"Anomaly: [bold yellow]{analysis.anomaly_type}[/bold yellow]")
        lines.append(f"\n[italic dim]{analysis.reasoning}[/italic dim]")
        return "\n".join(lines)

    def publish(self, snap: MarketSnapshot, analysis: YutaAnalysis, risk: RiskAssessment) -> None:
        color = DIRECTION_COLORS[analysis.direction]
        console.print(Panel(self.format(snap, analysis, risk),
            title=f"[bold {color}]YUTA SIGNAL[/bold {color}]",
            border_style=color, expand=False))
