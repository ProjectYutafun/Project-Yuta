import argparse
import asyncio
from yuta.agent import YutaAgent
from yuta.utils import get_logger

def main() -> None:
    parser = argparse.ArgumentParser(prog="yuta",
        description="YUTA — Autonomous AI agent for Solana perpetuals.")
    parser.add_argument("--once", action="store_true", help="Run a single scan and exit")
    parser.add_argument("--version", action="version", version="yuta 0.1.0")
    args = parser.parse_args()
    log = get_logger()
    log.info("Initializing YUTA...")
    agent = YutaAgent()
    asyncio.run(agent.run(once=args.once))

if __name__ == "__main__":
    main()
