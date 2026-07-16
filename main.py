"""
Seven of Nine - Main Application

Discord bot for STFC territory defense reminders with automatic territory sync.
"""

import asyncio
import logging
import sys

from discord import LoginFailure

from src.bot import SevenOfNineBot
from src.config import TOKEN
from src.scheduler import start_scheduler
from src.sync import start_daily_sync

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


async def main():
    """Main application entry point."""
    logger.info("Starting Seven of Nine...")

    bot = SevenOfNineBot()

    start_scheduler(bot)
    start_daily_sync()

    logger.info("Starting Discord bot...")
    try:
        await bot.start(TOKEN)
    except LoginFailure:
        logger.error("Failed to login to Discord. Check your TOKEN in .env file.")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
    finally:
        await bot.close()
        logger.info("Seven of Nine has been terminated.")


if __name__ == "__main__":
    try:
        try:
            import uvloop

            uvloop.install()
            logger.info("Using uvloop for event loop")
        except ImportError:
            logger.info("uvloop not available, using default event loop")

        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown complete.")
