"""
Territory defense reminder scheduler.
"""

import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import Schedule, get_session_maker, get_engine, utc_now
from src.config import DATABASE_URL

logger = logging.getLogger(__name__)


def calculate_next_send_time(day_of_week: int, hour: int, minute: int, tz_name: str = "UTC", advance_notice_minutes: int = 0) -> datetime:
    """
    Calculate the next send time for a weekly schedule.
    
    All times are treated as UTC with no timezone conversions.
    
    Args:
        day_of_week: Day of week (0=Monday, 6=Sunday)
        hour: Hour (0-23) in UTC - this is the defense/event time
        minute: Minute (0-59) in UTC - this is the defense/event time
        tz_name: Timezone name (IGNORED - kept only for backward compatibility)
        advance_notice_minutes: Minutes before the event to send the message
        
    Returns:
        Next datetime to send the message (naive UTC, for database storage)
        
    Note:
        The tz_name parameter is ignored and has no effect. All calculations
        are performed in UTC regardless of the value passed.
        
        The hour/minute parameters represent the defense/event time.
        The send time is calculated by subtracting advance_notice_minutes.
    """
    # Get current time in UTC - no conversions
    # Use naive datetime to match database storage convention
    now = utc_now()
    
    # Create a datetime for today at the specified defense time in UTC
    today_defense_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    # Calculate the send time for today (defense time - advance notice)
    today_send_time = today_defense_time - timedelta(minutes=advance_notice_minutes)
    
    # Calculate days until target day of week
    current_day = now.weekday()
    days_ahead = (day_of_week - current_day) % 7
    
    # If the target is today but the SEND TIME has passed, schedule for next week
    if days_ahead == 0 and now >= today_send_time:
        days_ahead = 7
    
    # Calculate the next defense time
    next_defense_time = today_defense_time + timedelta(days=days_ahead)
    
    # Calculate actual send time (defense time - advance notice)
    send_time = next_defense_time - timedelta(minutes=advance_notice_minutes)
    
    return send_time


async def update_schedule_next_send(session: AsyncSession, schedule: Schedule):
    """Update the next_send time for a schedule."""
    schedule.next_send = calculate_next_send_time(
        schedule.day_of_week,
        schedule.hour,
        schedule.minute,
        schedule.timezone,
        schedule.advance_notice_minutes
    )
    await session.commit()


async def check_and_send_reminders(bot):
    """Check for schedules that need to be sent and send them."""
    engine = get_engine(DATABASE_URL)
    SessionLocal = get_session_maker(engine)
    
    async with SessionLocal() as session:
        # Get all enabled schedules that are due
        # Use naive UTC to match database storage
        now = utc_now()
        
        result = await session.execute(
            select(Schedule).where(
                Schedule.enabled == True,
                Schedule.next_send <= now
            )
        )
        schedules = result.scalars().all()
        
        for schedule in schedules:
            logger.info(f"Processing schedule {schedule.id} for territory {schedule.territory_name}")
            
            # Store the old next_send value for timestamp calculation
            old_next_send = schedule.next_send
            
            # Update schedule IMMEDIATELY to prevent race condition
            # This ensures subsequent scheduler runs won't process this schedule again
            schedule.last_sent = now
            schedule.next_send = calculate_next_send_time(
                schedule.day_of_week,
                schedule.hour,
                schedule.minute,
                schedule.timezone,
                schedule.advance_notice_minutes
            )
            
            # COMMIT to database BEFORE sending message to prevent duplicate sends
            # Note: The schedule is always updated even if message sending fails later.
            # This is intentional to prevent infinite retry loops and duplicate sends.
            await session.commit()
            logger.info(f"Schedule {schedule.id} updated. Next send: {schedule.next_send}")
            
            # Get the role ID from guild config
            from src.database import GuildConfig, MessageTemplate
            guild_config_result = await session.execute(
                select(GuildConfig).where(GuildConfig.guild_id == schedule.guild_id)
            )
            guild_config = guild_config_result.scalar_one_or_none()
            role_id = guild_config.role_id if guild_config else None
            
            # Get the message template if specified
            message_content = None
            if schedule.template_id:
                template_result = await session.execute(
                    select(MessageTemplate).where(MessageTemplate.id == schedule.template_id)
                )
                template = template_result.scalar_one_or_none()
                if template:
                    message_content = template.content
            
            # Calculate the ACTUAL event time (not the send time)
            # The timestamp should show when the defense actually happens
            # Use the OLD next_send value to calculate the correct timestamp
            actual_event_time = old_next_send + timedelta(minutes=schedule.advance_notice_minutes)
            # Convert naive UTC datetime to timestamp (treat as UTC)
            timestamp = int(actual_event_time.replace(tzinfo=timezone.utc).timestamp())
            
            # Send the reminder
            success = await bot.send_territory_reminder(
                schedule.channel_id,
                schedule.territory_name,
                role_id,
                timestamp,
                message_content
            )
            
            if success:
                logger.info(f"Schedule {schedule.id} sent successfully")
            else:
                logger.error(f"Failed to send schedule {schedule.id}")
    
    await engine.dispose()


async def scheduler_task(bot):
    """Background task that checks for schedules to send."""
    logger.info("Starting scheduler task")
    
    while True:
        try:
            await check_and_send_reminders(bot)
        except Exception as e:
            logger.error(f"Error in scheduler task: {e}", exc_info=True)
        
        # Check every minute
        await asyncio.sleep(60)


def start_scheduler(bot):
    """Start the scheduler background task."""
    asyncio.create_task(scheduler_task(bot))
    logger.info("Scheduler started")
