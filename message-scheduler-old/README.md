<!-- PROJECT LOGO -->
<br />
<div align="center">

  <a href="https://github.com/ComputerEndProgram/locutus">
    <img src="docs/logo-black.svg" alt="Logo" width="180" height="180">
  </a>

<h3 align="center">Locutus</h3>

<p align="center">
    <a href="https://github.com/ComputerEndProgram/locutus/tags">
        <img alt="GitHub tag" src="https://img.shields.io/github/v/tag/ComputerEndProgram/locutus?label=release&sort=semver&style=for-the-badge" /></a>
    <a href="https://github.com/ComputerEndProgram/locutus/graphs/commit-activity">
        <img alt="GitHub commit activity" src="https://img.shields.io/github/commit-activity/m/ComputerEndProgram/locutus?style=for-the-badge&color=red"/></a>
    <a href="https://github.com/ComputerEndProgram/locutus/network/members">
        <img alt="Forks" src="https://img.shields.io/github/forks/ComputerEndProgram/locutus.svg?style=for-the-badge" /></a>
    <a href="https://github.com/ComputerEndProgram/locutus/stargazers">
        <img alt="Stars" src="https://img.shields.io/github/stars/ComputerEndProgram/locutus.svg?style=for-the-badge&color=yellowgreen" /></a>
    <a href="https://github.com/ComputerEndProgram/locutus/issues">
        <img alt="Issues" src="https://img.shields.io/github/issues/ComputerEndProgram/locutus.svg?style=for-the-badge" /></a>
    <a href="https://github.com/ComputerEndProgram/locutus/blob/main/LICENSE.txt">
        <img alt="License" src="https://img.shields.io/github/license/ComputerEndProgram/locutus.svg?style=for-the-badge" /></a>
    <a href="https://github.com/pre-commit/pre-commit">
        <img alt="pre-commit" src="https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&style=for-the-badge" /></a>
</p>

  <p align="center">
    A Discord bot with a web-based management panel for scheduling weekly recurring messages and territory defense reminders.
    <br />
    <a href="https://github.com/ComputerEndProgram/locutus#about-the-project"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="https://github.com/ComputerEndProgram/locutus/issues">Report Bug</a>
    ·
    <a href="https://github.com/ComputerEndProgram/locutus/issues">Request Feature</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#features">Features</a></li>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
        <li><a href="#configuration">Configuration</a></li>
        <li><a href="#usage">Usage</a></li>
      </ul>
    </li>
    <li><a href="#web-panel">Web Panel</a></li>
    <li><a href="#docker-deployment">Docker Deployment</a></li>
    <li><a href="#testing">Testing</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## About The Project

Locutus is a Discord bot designed for game alliances and communities that need to coordinate weekly schedules. It features a modern web-based management panel that allows users to easily set up and manage recurring message schedules, particularly useful for territory defense reminders and other weekly events.

### Features

* **Web-Based Management Panel** - Modern dark-themed UI with Discord OAuth authentication
* **Weekly Recurring Schedules** - Set up messages that repeat weekly at specific times
* **Multi-Guild Support** - Manage schedules across multiple Discord servers from one interface
* **Timezone Support** - Full timezone handling with automatic DST adjustments
* **Template System** - Create and customize message templates per guild
* **Advance Notifications** - Send reminders before scheduled events
* **Role Mentions** - Configure role mentions for important notifications
* **SQLite Database** - Lightweight, file-based storage

### Built With

[![Python][Python.org]][Python-url] [![discord.py][Discord.py]][Discordpy-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
## Getting Started

### Prerequisites

* **Python 3.13+** - [Download from python.org](https://www.python.org/downloads/) or install via package manager:
  ```sh
  # macOS/Linux with Homebrew
  brew install python@3.13
  
  # Debian/Ubuntu
  sudo add-apt-repository ppa:deadsnakes/ppa
  sudo apt update
  sudo apt install python3.13 python3.13-dev
  ```

* **Discord Bot Application** - Create one at the [Discord Developer Portal](https://discord.com/developers/applications):
  1. Create a new application
  2. Navigate to the **Bot** tab and create a bot
  3. Enable **SERVER MEMBERS INTENT** and **MESSAGE CONTENT INTENT** under Privileged Gateway Intents
  4. Navigate to **OAuth2** → **General** and add redirect URL: `http://localhost:8000/oauth/callback`
  5. Copy your **Client ID** and **Client Secret** for later
  6. Navigate to **OAuth2** → **URL Generator**, select **bot** and **applications.commands**, and grant these permissions:
     * Read Messages/View Channels
     * Send Messages
     * Send Messages in Thread
     * Embed Links
     * Attach Files
     * Read Message History
     * Mention Everyone
     * Use External Emojis
     * Use Slash Commands
  7. Use the generated URL to invite the bot to your server

### Installation

1. **Clone the repository**
   ```sh
   git clone https://github.com/ComputerEndProgram/locutus.git
   cd locutus
   ```

2. **Install dependencies**
   
   Choose one of these methods:
   
   **Using PDM (Recommended)**:
   ```sh
   # Install PDM: https://pdm.fming.dev/latest/#recommended-installation-method
   pdm install --prod -G speed --no-lock --no-editable
   ```
   
   **Using pip**:
   ```sh
   python3.13 -m pip install -U pip
   python3.13 -m pip install -U -r requirements.txt
   ```

### Configuration

1. **Copy the example environment file**
   ```sh
   cp .env.example .env
   ```

2. **Edit `.env` with your settings**
   ```dotenv
   # Bot Configuration
   TOKEN=your_discord_bot_token_here
   PREFIX=?
   SYNC_SLASH_COMMANDS=on
   DEFAULT_TIMEZONE=America/Vancouver
   
   # Web Panel Configuration
   LOCUTUS_BASE_URL=http://localhost:8000
   DISCORD_CLIENT_ID=your_discord_client_id_here
   DISCORD_CLIENT_SECRET=your_discord_client_secret_here
   DISCORD_OAUTH_REDIRECT_URI=http://localhost:8000/oauth/callback
   SESSION_SECRET=generate_a_random_secret_key_here
   WEB_UI_PORT=8000
   ```

   **Configuration Notes:**
   - Get `TOKEN` from your bot's page in Discord Developer Portal
   - Get `DISCORD_CLIENT_ID` and `DISCORD_CLIENT_SECRET` from OAuth2 → General
   - Generate `SESSION_SECRET` with: `python3.13 -c "import secrets; print(secrets.token_hex(32))"`
   - Set `SYNC_SLASH_COMMANDS=on` on first run, then change to `off` for normal usage

### Usage

**Start the bot:**
```sh
python3.13 start.py
```

**Start the web panel:**
```sh
python3.13 start_web.py
```

Then open your browser to `http://localhost:8000`

> **Tip:** For production, use a process manager like `systemd`, `supervisor`, or `pm2` to run both the bot and web panel simultaneously.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- WEB PANEL -->
## Web Panel

The web panel provides an intuitive interface for managing weekly recurring schedules without using Discord commands.

### Features

- **Discord OAuth Login** - Secure authentication using your Discord account
- **Multi-Guild Management** - Switch between all servers where the bot is present
- **Weekly Recurring Schedules** - Create reminders that repeat every week
- **Visual Schedule Editor** - Set day of week, time, and timezone with easy-to-use forms
- **Template System** - Create reusable message templates with placeholder support
- **Advance Notifications** - Send reminders X minutes before the scheduled time
- **Role Mentions** - Tag specific roles in notifications
- **Dark Mode UI** - Modern, comfortable interface

### Deployment

For production deployment, use a reverse proxy like Nginx or Caddy:

**Caddy Example** (`Caddyfile`):
```caddy
locutus.yourdomain.com {
    reverse_proxy localhost:8000
}
```

**Nginx Example**:
```nginx
server {
    listen 80;
    server_name locutus.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Important:** Update `LOCUTUS_BASE_URL` and `DISCORD_OAUTH_REDIRECT_URI` in your `.env` to match your production domain, and add the production redirect URL to your Discord application's OAuth2 settings.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- DOCKER -->
## Docker Deployment

[![Docker Pulls][docker-pulls-shield]][docker-pulls-url]
[![Docker Size][docker-size-shield]][docker-size-url]

You can deploy Locutus using Docker for easier management.

**Requirements:**
- Docker v19.03.0+
- Docker Compose Plugin

**Deployment Steps:**

1. **Clone the repository**
   ```sh
   git clone https://github.com/ComputerEndProgram/locutus.git
   cd locutus
   ```

2. **Configure environment**
   ```sh
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Deploy with Docker Compose**
   ```sh
   docker compose up -d
   ```

**Managing the container:**
```sh
# View logs
docker compose logs -f

# Stop the bot
docker compose down

# Restart the bot
docker compose restart
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- TESTING -->
## Testing

The bot includes comprehensive unit and integration tests.

**Run all tests:**
```sh
python3.13 -m unittest discover tests -v
```

**Run specific test files:**
```sh
python3.13 -m unittest tests.test_scheduler -v
python3.13 -m unittest tests.test_integration -v
```

**Test coverage includes:**
- Next-run calculation with DST handling
- Permission filtering
- Template rendering with placeholders
- Database operations (SQLAlchemy models and CRUD)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ROADMAP -->
## Roadmap

- [x] Web-based management panel
- [x] Weekly recurring schedules
- [x] Discord OAuth authentication
- [x] Multi-guild support
- [x] Template system with placeholders
- [x] Timezone support with DST handling
- [x] Docker deployment
- [x] Comprehensive test suite
- [ ] Role-based permissions for web panel
- [ ] Calendar view for scheduled messages
- [ ] Webhook support for external integrations
- [ ] Mobile-responsive web UI improvements

See the [open issues](https://github.com/ComputerEndProgram/locutus/issues) for a full list of proposed features and known issues.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTRIBUTING -->
## Contributing

Contributions are greatly appreciated! If you have suggestions or improvements, please fork the repo and create a pull request.

**Development Setup:**

1. Fork the Project
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/locutus.git`
3. Install dependencies: `pdm sync --clean -G:all`
4. Install pre-commit hooks: `pre-commit install`
5. Create your Feature Branch: `git checkout -b feature/AmazingFeature`
6. Make your changes and format code: `black .`
7. Run tests: `python3.13 -m unittest discover tests -v`
8. Commit your Changes: `git commit -m 'Add some AmazingFeature'`
9. Push to the Branch: `git push origin feature/AmazingFeature`
10. Open a Pull Request

**Dependency Management:**

We use [PDM](https://pdm.fming.dev/latest/) for dependency management:

```sh
# Add package
pdm add <package-name>

# Add dev dependency
pdm add -dG lint <package-name>

# Update package
pdm update <package-name>

# Remove package
pdm remove <package-name>

# Export requirements.txt
pdm export --pyproject --without-hashes --prod -G:all -o requirements.txt
```

**Pre-commit Hooks:**

We use [pre-commit](https://pre-commit.com/) to ensure code quality:
```sh
# Install hooks
pre-commit install

# Run manually
pre-commit run -a
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LICENSE -->
## License

Distributed under GNU General Public License v3.0. See `LICENSE.txt` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTACT -->
## Contact

Project Link: [https://github.com/ComputerEndProgram/locutus](https://github.com/ComputerEndProgram/locutus)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

* Forked from [Taaku18/discord-message-scheduler](https://github.com/Taaku18/discord-message-scheduler)
* Inspired by [bjsbrar/DiscordMessageScheduler](https://github.com/bjsbrar/DiscordMessageScheduler)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

[docker-pulls-shield]: https://img.shields.io/docker/pulls/taaku18/dms?color=E78963
[docker-pulls-url]: https://hub.docker.com/r/taaku18/dms
[docker-size-shield]: https://img.shields.io/docker/image-size/taaku18/dms?color=6661AB
[docker-size-url]: https://hub.docker.com/r/taaku18/dms
[Python.org]: https://img.shields.io/badge/Python-3.13-45697E?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://python.org
[Discord.py]: https://img.shields.io/badge/discord.py-0769AD?style=for-the-badge&logo=discord&logoColor=white
[Discordpy-url]: https://github.com/Rapptz/discord.py
