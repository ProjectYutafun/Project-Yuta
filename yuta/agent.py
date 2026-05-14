import asyncio
from yuta.data_collectors import JupiterCollector, DriftCollector, ZetaCollector
from yuta.reasoning import YutaAnalyzer
from yuta.risk import RiskScorer
from yuta.publishers import CLIPublisher, TelegramPublisher
from yuta.utils import get_config, get_logger

SYMBOLS = ["SOL-PERP", "BTC-PERP", "ETH-PERP"]

class YutaAgent:
    def __init__(self):
        cfg = get_config()
        self._log = get_logger()
        self._collectors = [
            JupiterCollector(api_key=cfg.birdeye_api_key),
            DriftCollector(api_key=cfg.birdeye_api_key),
            ZetaCollector(api_key=cfg.birdeye_api_key),
        ]
        self._analyzer = YutaAnalyzer(
            api_key=cfg.anthropic_api_key,
            funding_threshold=cfg.anomaly_threshold_funding,
            volume_threshold=cfg.anomaly_threshold_volume,
        )
        self._scorer = RiskScorer()
        self._cli = CLIPublisher()
        self._telegram: TelegramPublisher | None = (
            TelegramPublisher(token=cfg.telegram_bot_token, chat_id=cfg.telegram_chat_id)
            if cfg.telegram_bot_token and cfg.telegram_chat_id else None
        )
        self._interval = cfg.poll_interval

    async def _scan(self, symbol: str) -> None:
        for collector in self._collectors:
            try:
                snap = await collector.collect(symbol)
                analysis = self._analyzer.analyze(snap)
                if analysis.direction == "WAIT" and not analysis.anomaly_detected:
                    self._log.debug(f"[{collector.__class__.__name__}] {symbol}: WAIT — no anomaly")
                    continue
                risk = self._scorer.score(analysis)
                self._cli.publish(snap, analysis, risk)
                if self._telegram:
                    await self._telegram.send(snap, analysis, risk)
            except Exception as exc:
                self._log.warning(f"[{collector.__class__.__name__}] {symbol} skipped: {exc}")

    async def run(self, once: bool = False) -> None:
        self._log.info("YUTA is online. Reading cursed energy...")
        while True:
            for symbol in SYMBOLS:
                await self._scan(symbol)
            if once:
                break
            self._log.info(f"Next scan in {self._interval}s")
            await asyncio.sleep(self._interval)
