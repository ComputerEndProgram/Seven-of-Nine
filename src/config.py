"""
Configuration loading from environment variables.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# Discord Bot Configuration
TOKEN = os.getenv("TOKEN", "")
SYNC_SLASH_COMMANDS = os.getenv("SYNC_SLASH_COMMANDS", "off").lower() == "on"

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./seven_of_nine.db")
