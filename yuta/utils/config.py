import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass(frozen=True)
class Config:
    birdeye_api_key: str
    anthropic_api_key: str
    telegram_bot_token: str
    telegram_chat_id: str
    poll_interval: int
    anomaly_threshold_funding: float
    anomaly_threshold_volume: float
    log_level: str

_config: Config | None = None

def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config(
            birdeye_api_key=os.environ.get("BIRDEYE_API_KEY", ""),
            anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
            telegram_bot_token=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=os.environ.get("TELEGRAM_CHAT_ID", ""),
            poll_interval=int(os.environ.get("POLL_INTERVAL", "300")),
            anomaly_threshold_funding=float(os.environ.get("ANOMALY_THRESHOLD_FUNDING", "0.001")),
            anomaly_threshold_volume=float(os.environ.get("ANOMALY_THRESHOLD_VOLUME", "2.0")),
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
        )
    return _config
