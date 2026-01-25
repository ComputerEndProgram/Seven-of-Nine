"""
Configuration loading from environment variables.
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Discord Bot Configuration
TOKEN = os.getenv("TOKEN", "")
SYNC_SLASH_COMMANDS = os.getenv("SYNC_SLASH_COMMANDS", "off").lower() == "on"

# Web Dashboard Configuration
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID", "")
DISCORD_CLIENT_SECRET = os.getenv("DISCORD_CLIENT_SECRET", "")
DISCORD_OAUTH_REDIRECT_URI = os.getenv("DISCORD_OAUTH_REDIRECT_URI", "http://localhost:8000/oauth/callback")
SESSION_SECRET = os.getenv("SESSION_SECRET", "change-this-secret-key")

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./seven_of_nine.db")

# Web Server
WEB_UI_PORT = int(os.getenv("WEB_UI_PORT", "8000"))
