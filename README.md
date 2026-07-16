# Seven of Nine — Territory Defense Scheduler

A Discord bot for Star Trek Fleet Command territory defense reminders. Named after the Borg character Seven of Nine from Star Trek: Voyager.

Configure alliances with slash commands. The bot fetches owned territories (and their UTC defence windows) automatically and keeps schedules up to date.

## Features

- **Slash-command setup** — `/config` per alliance (server, tag, region, channel, role, early notice, language)
- **Multi-alliance** — run `/config` multiple times; each alliance gets its own channel
- **Auto territory sync** — daily refresh from public STFC / territory.lol data; also on `/config` and `/sync`
- **English & German** message templates
- **Advance notice** — send 0 / 5 / 10 minutes before defence time
- **Auto-publish** in announcement channels
- **UTC scheduling** — Discord shows local time via `<t:...>` timestamps

## Prerequisites

- **Python 3.12+**
- A Discord bot application from the [Discord Developer Portal](https://discord.com/developers/applications)

## Discord Application Setup

1. Create an application and add a bot.
2. Enable **SERVER MEMBERS INTENT** and **MESSAGE CONTENT INTENT**.
3. Copy the bot token.
4. Invite the bot with scopes `bot` + `applications.commands` and permissions:
   - View Channels, Send Messages, Manage Messages (for publish), Embed Links, Mention Everyone, Use Slash Commands

OAuth client credentials are **not** required (no web dashboard).

## Installation

```bash
git clone https://github.com/ComputerEndProgram/Seven-of-Nine.git
cd Seven-of-Nine
python3 -m pip install -U pip
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```
TOKEN=your_discord_bot_token_here
SYNC_SLASH_COMMANDS=on
DATABASE_URL=sqlite+aiosqlite:///./seven_of_nine.db
```

Set `SYNC_SLASH_COMMANDS=on` for the first run (registers slash commands), then you can set it to `off`.

Optional: upgrade an existing database:

```bash
python3 migrate_db.py
```

## Usage

```bash
python3 main.py
```

### Slash commands

| Command | Description |
|---------|-------------|
| `/config` | Add or update an alliance (`server`, `tag`, `region`, `channel`, `role`, `early_notice`, `template`) |
| `/remove` | Remove an alliance and its schedules |
| `/alliances` | List configured alliances |
| `/sync` | Refresh territories now (optional `server` / `tag` filter) |
| `/info` | Bot help |

`/config`, `/remove`, and `/sync` require **Manage Server**.

Example:

```
/config server:106 tag:DTB region:EU channel:#td-dtb role:@TD early_notice:5 template:German
```

Territories are fetched immediately. Ownership changes are picked up on the daily sync (or `/sync`).

## Message Format

```
🛸 Territory Defense Notification: [Territory Name]

@Role

A Territory Defense is scheduled for [Timestamp].

— Transmission complete.
```

German template available via `/config` → `template: German`.

## Docker

```bash
cp .env.example .env
# edit .env
docker compose up -d
docker compose logs -f
```

## systemd (example)

```ini
[Unit]
Description=Seven of Nine Territory Defense Bot
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/Seven-of-Nine
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

**Bot won't start** — check `TOKEN` and bot intents in the Developer Portal.

**Slash commands missing** — set `SYNC_SLASH_COMMANDS=on`, restart once, wait a few minutes for global command propagation.

**No territories on `/config`** — verify server number and tag; the alliance must currently own territory on that server.

**Reminders not sending** — confirm the bot can send (and publish, if news channel) in the configured channel; check logs for scheduler errors.

## Technical Details

- **Language**: Python 3.12+
- **Bot**: discord.py 2.5.2
- **Database**: SQLite + SQLAlchemy (async)
- **Data**: `api.stfc.pro/stfc_territories` + territory.lol static region JSON

## License

GNU General Public License v3.0 — see LICENSE.

---

*Seven of Nine, Tertiary Adjunct of Unimatrix 01*  
*Resistance is futile.*
