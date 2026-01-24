# Seven of Nine - Implementation Summary

## Overview
Successfully implemented a Discord bot named "Seven of Nine" for Star Trek Fleet Command territory defense reminders. The bot features a web-based admin panel and combines both the bot and web server in a single application.

## Key Features Implemented

### 1. Discord Bot (`src/bot.py`)
- Single slash command: `/info` - Shows bot information and dashboard link
- Auto-publishing messages in announcement channels
- Message format with territory name, role mentions, and Discord timestamps
- Proper intent configuration (guilds, members, message_content)

### 2. Web Dashboard (`src/web.py`)
- Discord OAuth2 authentication with session management
- Guild filtering by "Manage Server" permission
- Schedule management interface with:
  - Territory selection from JSON presets
  - Channel selection
  - Day of week selection (Monday-Sunday)
  - 24-hour time input (UTC)
  - Enable/disable toggle
  - Delete functionality
- Configuration tab for role ID setup
- Security headers (CSP, X-Frame-Options, etc.)

### 3. Scheduler (`src/scheduler.py`)
- Weekly recurring schedule calculation
- Timezone support (UTC with pytz)
- Background task that checks every minute
- Automatic calculation of next send time
- Database persistence of schedule state

### 4. Database (`src/database.py`)
- SQLite with async SQLAlchemy
- Two main models:
  - `GuildConfig`: Stores role ID per guild
  - `Schedule`: Stores territory defense schedules
- Automatic database initialization

### 5. Territory Presets (`territory_presets.json`)
- Easily configurable JSON file
- Default territories: Astrida, Corvus, Kaikara, Morada, Talios, Xind
- Can be edited without code changes

## Architecture

### Single Application Design
- `main.py` starts both bot and web server
- Bot runs in main asyncio loop
- Web server runs in background thread using uvicorn
- Shared application state for bot-web communication

### Security
- All dependencies checked for vulnerabilities
- `python-multipart` updated to >=0.0.18 (fixed CVEs)
- CSP headers to prevent XSS
- Secure session cookies with signed tokens
- No secrets in code (all in .env)

### Deployment Options
1. **Direct Python**: `python3 main.py`
2. **Docker**: `docker compose up -d`
3. **Systemd**: Service file example in README
4. **Reverse Proxy**: Caddy configuration included

## Testing
All core functionality tested:
- ✓ Module imports
- ✓ Schedule calculation
- ✓ Territory presets loading
- ✓ Guild permission filtering
- ✓ Database initialization and operations
- ✓ No CodeQL security alerts

## Files Created
```
Seven-of-Nine/
├── main.py                      # Main application entry point
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Project metadata
├── .env.example                # Environment configuration template
├── .gitignore                  # Git ignore rules
├── Dockerfile                  # Docker container definition
├── docker-compose.yml          # Docker Compose configuration
├── LICENSE.txt                 # GPL-3.0 license
├── README.md                   # Comprehensive documentation
├── generate_secret.py          # Helper for session secret generation
├── territory_presets.json      # Configurable territory list
├── src/
│   ├── bot.py                 # Discord bot implementation
│   ├── config.py              # Configuration loading
│   ├── database.py            # Database models and setup
│   ├── scheduler.py           # Weekly schedule logic
│   └── web.py                 # FastAPI web dashboard
└── templates/
    ├── base.html              # Base template with Borg theme
    ├── index.html             # Home page
    ├── guilds.html            # Guild selection page
    └── guild.html             # Schedule management page
```

## Design Philosophy
Following the "Borg efficiency" principle:
- **Simple**: Blunt, dark-themed UI without unnecessary elements
- **Efficient**: Single application, minimal dependencies
- **Focused**: Only what's needed for territory defense reminders
- **Reliable**: Proper error handling and logging

## Message Format
```
🛸 Territory Defense Notification: [Territory Name]

@Role

A Territory Defense is scheduled for [Timestamp].

— Transmission complete.
```

The timestamp uses Discord's format (`<t:timestamp:F>`) which automatically converts to each user's local timezone.

## Future Enhancements (Not Implemented)
- Multiple timezone support beyond UTC
- Custom territory names via web UI
- Notification preview
- Schedule edit functionality
- Multiple schedules per territory
- Calendar view

## Compliance with Requirements
✓ Admin panel only (no Discord scheduling commands)
✓ Named after Seven of Nine
✓ Simple, Borg-themed dashboard
✓ Guild filtering by Manage Server permission
✓ Territory defense for STFC
✓ Weekly (7-day) recurring schedules
✓ Preset territory list (JSON)
✓ Message template with placeholders
✓ Configuration tab for role ID
✓ Day selection (Monday-Sunday)
✓ 24-hour time selector with UTC
✓ Auto-publish in announcement channels
✓ Reverse proxy compatible (Caddy)
✓ Single application (bot + dashboard)
✓ Simple README with setup instructions
✓ No screenshots needed (text only documentation)
