"""
Seven of Nine - Main Application

This application combines the Discord bot and web dashboard into a single process.
"""

import asyncio
import logging
import sys
import threading

import uvicorn
from discord import LoginFailure

from src.bot import SevenOfNineBot
from src.web import app
from src.config import WEB_UI_PORT, TOKEN
from src.scheduler import start_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def run_web_server():
    """Run the web server in a separate thread."""
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=WEB_UI_PORT,
        log_level="info"
    )


async def main():
    """Main application entry point."""
    logger.info("Starting Seven of Nine...")
    
    # Create bot instance
    bot = SevenOfNineBot()
    
    # Attach bot to web app state so web routes can access it
    app.state.bot = bot
    
    # Start web server in background thread
    logger.info(f"Starting web server on port {WEB_UI_PORT}...")
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    web_thread.start()
    
    # Give web server a moment to start
    await asyncio.sleep(2)
    
    # Start scheduler
    start_scheduler(bot)
    
    # Start bot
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
        # Use uvloop if available for better performance
        try:
            import uvloop
            uvloop.install()
            logger.info("Using uvloop for event loop")
        except ImportError:
            logger.info("uvloop not available, using default event loop")
        
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown complete.")
