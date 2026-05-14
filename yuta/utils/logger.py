import logging
from rich.logging import RichHandler
from rich.console import Console
console = Console()
_logger: logging.Logger | None = None

def get_logger(name: str = "yuta") -> logging.Logger:
    global _logger
    if _logger is None:
        logging.basicConfig(level=logging.INFO, format="%(message)s",
            handlers=[RichHandler(console=console, rich_tracebacks=True, show_path=False)])
        _logger = logging.getLogger(name)
    return _logger
