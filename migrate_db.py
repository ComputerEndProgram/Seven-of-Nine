"""
Database migration script to add message templates support.

This script adds:
1. message_templates table
2. template_id column to schedules table
3. advance_notice_minutes column to schedules table
"""

import asyncio
import logging
import sys

from sqlalchemy import text
from src.database import get_engine, ensure_default_templates, get_session_maker
from src.config import DATABASE_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate():
    """Run database migration."""
    engine = get_engine(DATABASE_URL)
    
    async with engine.begin() as conn:
        # Check if message_templates table exists
        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='message_templates'"
        ))
        if not result.fetchone():
            logger.info("Creating message_templates table...")
            await conn.execute(text("""
                CREATE TABLE message_templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name VARCHAR NOT NULL,
                    content VARCHAR NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """))
            logger.info("message_templates table created")
        else:
            logger.info("message_templates table already exists")
        
        # Check if template_id column exists in schedules table
        result = await conn.execute(text("PRAGMA table_info(schedules)"))
        columns = [row[1] for row in result.fetchall()]
        
        if 'template_id' not in columns:
            logger.info("Adding template_id column to schedules table...")
            await conn.execute(text(
                "ALTER TABLE schedules ADD COLUMN template_id INTEGER"
            ))
            logger.info("template_id column added")
        else:
            logger.info("template_id column already exists")
        
        # Check if advance_notice_minutes column exists in schedules table
        result = await conn.execute(text("PRAGMA table_info(schedules)"))
        columns = [row[1] for row in result.fetchall()]
        
        if 'advance_notice_minutes' not in columns:
            logger.info("Adding advance_notice_minutes column to schedules table...")
            await conn.execute(text(
                "ALTER TABLE schedules ADD COLUMN advance_notice_minutes INTEGER DEFAULT 0"
            ))
            logger.info("advance_notice_minutes column added")
        else:
            logger.info("advance_notice_minutes column already exists")
    
    # Ensure default templates exist
    SessionLocal = get_session_maker(engine)
    async with SessionLocal() as session:
        await ensure_default_templates(session)
    
    await engine.dispose()
    logger.info("Migration complete!")


if __name__ == "__main__":
    try:
        asyncio.run(migrate())
    except Exception as e:
        logger.error(f"Migration failed: {e}", exc_info=True)
        sys.exit(1)
