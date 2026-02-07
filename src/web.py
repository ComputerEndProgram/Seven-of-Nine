"""
Web dashboard for Seven of Nine territory defense scheduler.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import FastAPI, Request, HTTPException, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeTimedSerializer, BadSignature
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import (
    DISCORD_CLIENT_ID,
    DISCORD_CLIENT_SECRET,
    DISCORD_OAUTH_REDIRECT_URI,
    SESSION_SECRET,
    BASE_URL,
)
from src.database import GuildConfig, Schedule, MessageTemplate, get_session_maker, get_engine, init_db, ensure_default_templates
from src.config import DATABASE_URL

logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(title="Seven of Nine - Territory Defense Scheduler")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Add middleware for security headers
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses."""
    response = await call_next(request)
    # Simple CSP that allows inline styles and scripts (for simplicity)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; "
        "img-src 'self' https://cdn.discordapp.com data:; "
        "connect-src 'self' https://discord.com; "
        "form-action 'self';"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

# Templates
templates = Jinja2Templates(directory="templates")

# Session serializer
serializer = URLSafeTimedSerializer(SESSION_SECRET)

# Database
engine = get_engine(DATABASE_URL)
SessionLocal = get_session_maker(engine)


# Dependency to get DB session
async def get_db():
    """Get database session."""
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Session management
def get_session_data(request: Request) -> dict | None:
    """Get session data from cookie."""
    session_cookie = request.cookies.get("session")
    if not session_cookie:
        return None
    try:
        return serializer.loads(session_cookie, max_age=86400 * 7)  # 7 days
    except BadSignature:
        return None


def create_session_cookie(data: dict) -> str:
    """Create a signed session cookie."""
    return serializer.dumps(data)


async def require_auth(request: Request) -> dict:
    """Require authentication, raise 401 if not authenticated."""
    session_data = get_session_data(request)
    if not session_data:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return session_data


async def get_user_guilds(access_token: str) -> list[dict]:
    """Fetch user's guilds from Discord API."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://discord.com/api/v10/users/@me/guilds",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        if response.status_code == 401:
            return []
        
        response.raise_for_status()
        return response.json()


def filter_guilds_with_manage_permission(guilds: list[dict], bot_guild_ids: list[int]) -> list[dict]:
    """
    Filter guilds where user has Manage Server permission and bot is present.
    
    Permission value 0x20 (32) = MANAGE_GUILD
    """
    MANAGE_GUILD = 0x20
    
    filtered = []
    for guild in guilds:
        guild_id = int(guild["id"])
        permissions = int(guild.get("permissions", 0))
        
        # Check if user has Manage Server permission and bot is in the guild
        if (permissions & MANAGE_GUILD) and guild_id in bot_guild_ids:
            filtered.append(guild)
    
    return filtered


def load_territory_presets() -> list[str]:
    """Load territory presets from JSON file."""
    try:
        with open("territory_presets.json", "r") as f:
            data = json.load(f)
            return data.get("territories", [])
    except FileNotFoundError:
        logger.warning("Territory presets file not found, using empty list")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in territory presets file: {e}")
        return []
    except Exception as e:
        logger.error(f"Error loading territory presets: {e}")
        return []


def save_territory_presets(territories: list[str]) -> bool:
    """Save territory presets to JSON file."""
    try:
        with open("territory_presets.json", "w") as f:
            json.dump({"territories": sorted(territories)}, f, indent=2)
        logger.info(f"Saved {len(territories)} territory presets")
        return True
    except PermissionError:
        logger.error("Permission denied writing to territory presets file")
        return False
    except OSError as e:
        logger.error(f"OS error writing territory presets file: {e}")
        return False
    except Exception as e:
        logger.error(f"Error saving territory presets: {e}")
        return False


# Routes

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Home page - redirect to guilds if logged in."""
    session_data = get_session_data(request)
    
    # If logged in, redirect to guilds page
    if session_data:
        return RedirectResponse("/guilds", status_code=303)
    
    # Otherwise show landing page
    return templates.TemplateResponse("index.html", {
        "request": request,
        "logged_in": False,
        "base_url": BASE_URL
    })


@app.get("/login")
async def login():
    """Redirect to Discord OAuth."""
    oauth_url = (
        f"https://discord.com/api/oauth2/authorize"
        f"?client_id={DISCORD_CLIENT_ID}"
        f"&redirect_uri={DISCORD_OAUTH_REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=identify%20guilds"
    )
    return RedirectResponse(oauth_url)


@app.get("/oauth/callback")
async def oauth_callback(code: str, request: Request):
    """Handle OAuth callback from Discord."""
    async with httpx.AsyncClient() as client:
        # Exchange code for access token
        token_response = await client.post(
            "https://discord.com/api/v10/oauth2/token",
            data={
                "client_id": DISCORD_CLIENT_ID,
                "client_secret": DISCORD_CLIENT_SECRET,
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": DISCORD_OAUTH_REDIRECT_URI,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if token_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get access token")
        
        token_data = token_response.json()
        access_token = token_data["access_token"]
        
        # Get user info
        user_response = await client.get(
            "https://discord.com/api/v10/users/@me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        user_data = user_response.json()
        
        # Create session
        session_data = {
            "user_id": user_data["id"],
            "username": user_data["username"],
            "access_token": access_token,
        }
        session_cookie = create_session_cookie(session_data)
        
        response = RedirectResponse("/guilds", status_code=303)
        response.set_cookie(
            key="session",
            value=session_cookie,
            max_age=86400 * 7,  # 7 days
            httponly=True,
            samesite="lax"
        )
        return response


@app.get("/logout")
async def logout():
    """Logout and clear session."""
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("session")
    return response


@app.get("/guilds", response_class=HTMLResponse)
async def guilds_page(request: Request, session_data: dict = Depends(require_auth)):
    """List guilds where user has Manage Server permission."""
    access_token = session_data["access_token"]
    
    # Get user's guilds
    user_guilds = await get_user_guilds(access_token)
    
    # Get bot's guilds (from bot instance)
    # For now, we'll get all guilds from the database
    # In production, this should be updated by the bot
    bot_guild_ids = []
    if hasattr(app.state, "bot") and app.state.bot:
        bot_guild_ids = [guild.id for guild in app.state.bot.guilds]
    
    # Filter guilds
    filtered_guilds = filter_guilds_with_manage_permission(user_guilds, bot_guild_ids)
    
    return templates.TemplateResponse("guilds.html", {
        "request": request,
        "guilds": filtered_guilds,
        "username": session_data["username"],
        "logged_in": True
    })


@app.get("/guild/{guild_id}", response_class=HTMLResponse)
async def guild_dashboard(
    guild_id: int,
    request: Request,
    session_data: dict = Depends(require_auth),
    db: AsyncSession = Depends(get_db)
):
    """Guild dashboard for managing schedules."""
    access_token = session_data["access_token"]
    
    # Verify user has access to this guild
    user_guilds = await get_user_guilds(access_token)
    bot_guild_ids = []
    if hasattr(app.state, "bot") and app.state.bot:
        bot_guild_ids = [guild.id for guild in app.state.bot.guilds]
    
    filtered_guilds = filter_guilds_with_manage_permission(user_guilds, bot_guild_ids)
    guild_ids = [int(g["id"]) for g in filtered_guilds]
    
    if guild_id not in guild_ids:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get guild info
    guild_info = next((g for g in user_guilds if int(g["id"]) == guild_id), None)
    if not guild_info:
        raise HTTPException(status_code=404, detail="Guild not found")
    
    # Get guild config
    result = await db.execute(
        select(GuildConfig).where(GuildConfig.guild_id == guild_id)
    )
    guild_config = result.scalar_one_or_none()
    
    # Get schedules
    result = await db.execute(
        select(Schedule).where(Schedule.guild_id == guild_id).order_by(Schedule.created_at.desc())
    )
    schedules = result.scalars().all()
    
    # Get all templates for reference
    result = await db.execute(select(MessageTemplate))
    all_templates = {t.id: t for t in result.scalars().all()}
    
    # Get bot's channels for this guild
    channels = []
    if hasattr(app.state, "bot") and app.state.bot:
        guild_obj = app.state.bot.get_guild(guild_id)
        if guild_obj:
            channels = [
                {"id": ch.id, "name": ch.name}
                for ch in guild_obj.text_channels
                if ch.permissions_for(guild_obj.me).send_messages
            ]
    
    # Load territory presets
    territories = load_territory_presets()
    
    # Get message templates
    result = await db.execute(select(MessageTemplate))
    message_templates = result.scalars().all()
    
    return templates.TemplateResponse("guild.html", {
        "request": request,
        "guild": guild_info,
        "guild_config": guild_config,
        "schedules": schedules,
        "channels": channels,
        "territories": territories,
        "message_templates": message_templates,
        "all_templates": all_templates,
        "username": session_data["username"],
        "logged_in": True
    })


@app.post("/guild/{guild_id}/config")
async def update_guild_config(
    guild_id: int,
    role_id: Optional[str] = Form(None),
    session_data: dict = Depends(require_auth),
    db: AsyncSession = Depends(get_db)
):
    """Update guild configuration."""
    # Verify access (simplified for now)
    
    # Get or create guild config
    result = await db.execute(
        select(GuildConfig).where(GuildConfig.guild_id == guild_id)
    )
    guild_config = result.scalar_one_or_none()
    
    if guild_config:
        guild_config.role_id = int(role_id) if role_id else None
        guild_config.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    else:
        guild_config = GuildConfig(
            guild_id=guild_id,
            role_id=int(role_id) if role_id else None
        )
        db.add(guild_config)
    
    await db.commit()
    
    return RedirectResponse(f"/guild/{guild_id}", status_code=303)


@app.post("/guild/{guild_id}/schedule")
async def create_schedule(
    guild_id: int,
    channel_id: int = Form(...),
    territory_name: str = Form(...),
    day_of_week: int = Form(...),
    hour: int = Form(...),
    minute: int = Form(...),
    timezone: str = Form("UTC"),
    template_id: Optional[int] = Form(None),
    advance_notice_minutes: int = Form(0),
    session_data: dict = Depends(require_auth),
    db: AsyncSession = Depends(get_db)
):
    """Create a new schedule."""
    from src.scheduler import calculate_next_send_time
    
    # Create schedule
    schedule = Schedule(
        guild_id=guild_id,
        channel_id=channel_id,
        territory_name=territory_name,
        day_of_week=day_of_week,
        hour=hour,
        minute=minute,
        timezone=timezone,
        template_id=template_id,
        advance_notice_minutes=advance_notice_minutes,
        next_send=calculate_next_send_time(day_of_week, hour, minute, timezone, advance_notice_minutes)
    )
    
    db.add(schedule)
    await db.commit()
    
    return RedirectResponse(f"/guild/{guild_id}", status_code=303)


@app.post("/guild/{guild_id}/schedule/{schedule_id}/delete")
async def delete_schedule(
    guild_id: int,
    schedule_id: int,
    session_data: dict = Depends(require_auth),
    db: AsyncSession = Depends(get_db)
):
    """Delete a schedule."""
    await db.execute(
        delete(Schedule).where(
            Schedule.id == schedule_id,
            Schedule.guild_id == guild_id
        )
    )
    await db.commit()
    
    return RedirectResponse(f"/guild/{guild_id}", status_code=303)


@app.post("/guild/{guild_id}/schedule/{schedule_id}/toggle")
async def toggle_schedule(
    guild_id: int,
    schedule_id: int,
    session_data: dict = Depends(require_auth),
    db: AsyncSession = Depends(get_db)
):
    """Toggle schedule enabled/disabled."""
    result = await db.execute(
        select(Schedule).where(
            Schedule.id == schedule_id,
            Schedule.guild_id == guild_id
        )
    )
    schedule = result.scalar_one_or_none()
    
    if schedule:
        schedule.enabled = not schedule.enabled
        await db.commit()
    
    return RedirectResponse(f"/guild/{guild_id}", status_code=303)


@app.get("/territories", response_class=HTMLResponse)
async def territories_page(request: Request, session_data: dict = Depends(require_auth)):
    """Manage territory presets."""
    territories = load_territory_presets()
    
    return templates.TemplateResponse("territories.html", {
        "request": request,
        "territories": territories,
        "username": session_data["username"],
        "logged_in": True
    })


@app.post("/territories/add")
async def add_territory(
    territory_name: str = Form(...),
    session_data: dict = Depends(require_auth)
):
    """Add a new territory preset."""
    territories = load_territory_presets()
    
    # Clean and validate the territory name
    territory_name = territory_name.strip()
    if not territory_name:
        raise HTTPException(status_code=400, detail="Territory name cannot be empty")
    
    # Check if it already exists (case-insensitive) - optimized for performance
    territory_lower = {t.lower() for t in territories}
    if territory_name.lower() in territory_lower:
        raise HTTPException(status_code=400, detail="Territory already exists")
    
    territories.append(territory_name)
    if not save_territory_presets(territories):
        raise HTTPException(status_code=500, detail="Failed to save territory presets")
    
    return RedirectResponse("/territories", status_code=303)


@app.post("/territories/{territory_name}/delete")
async def delete_territory(
    territory_name: str,
    session_data: dict = Depends(require_auth)
):
    """Delete a territory preset."""
    territories = load_territory_presets()
    
    # Remove the territory (case-sensitive)
    if territory_name in territories:
        territories.remove(territory_name)
        save_territory_presets(territories)
    
    return RedirectResponse("/territories", status_code=303)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    await init_db(engine)
    logger.info("Database initialized")
    
    # Ensure default templates exist
    async with SessionLocal() as session:
        await ensure_default_templates(session)
