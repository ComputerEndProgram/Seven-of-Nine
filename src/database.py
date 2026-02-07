"""
Database models for Seven of Nine territory defense scheduler.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import BigInteger, String, Integer, DateTime, Boolean, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

logger = logging.getLogger(__name__)


def utc_now() -> datetime:
    """
    Get current UTC time as naive datetime for database storage.
    
    Returns naive datetime to maintain consistency with SQLAlchemy's DateTime
    column behavior, which stores naive UTC datetimes by convention.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    """Base class for all models."""
    pass


class GuildConfig(Base):
    """Guild configuration for territory defense reminders."""
    __tablename__ = "guild_config"
    
    guild_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    role_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, onupdate=utc_now)


class MessageTemplate(Base):
    """Message template for territory defense reminders."""
    __tablename__ = "message_templates"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class Schedule(Base):
    """Territory defense schedule."""
    __tablename__ = "schedules"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    guild_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    channel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    territory_name: Mapped[str] = mapped_column(String, nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    hour: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-23
    minute: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-59
    timezone: Mapped[str] = mapped_column(String, default="UTC")
    template_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # References MessageTemplate
    advance_notice_minutes: Mapped[int] = mapped_column(Integer, default=0)  # Minutes before event to send
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    last_sent: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    next_send: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, onupdate=utc_now)


def get_engine(database_url: str):
    """Get database engine."""
    return create_async_engine(database_url, echo=False)


def get_session_maker(engine):
    """Get session maker."""
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db(engine):
    """Initialize database."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def ensure_default_templates(session: AsyncSession):
    """Ensure default message templates exist."""
    result = await session.execute(select(MessageTemplate))
    existing_templates = result.scalars().all()
    
    if not existing_templates:
        # English template
        english_template = MessageTemplate(
            name="English Default",
            content=(
                "**🛸 Territory Defense Notification: {system_name}**\n\n"
                "{role_mention}\n\n"
                "A Territory Defense is scheduled for **<t:{timestamp}:F>** (<t:{timestamp}:R>).\n\n"
                "— Transmission complete."
            )
        )
        session.add(english_template)
        
        # German template
        german_template = MessageTemplate(
            name="German Default",
            content=(
                "**🛸 Benachrichtigung zur Gebietsverteidigung: {system_name}**\n\n"
                "{role_mention}\n\n"
                "Eine Gebietsverteidigung ist geplant für **<t:{timestamp}:F>** (<t:{timestamp}:R>).\n\n"
                "— Übertragung beendet."
            )
        )
        session.add(german_template)
        
        await session.commit()
        logger.info("Initialized default message templates")
