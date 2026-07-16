"""
Database migration for alliance bindings and schedule columns.
"""

import asyncio
import logging
import sys

from sqlalchemy import text

from src.config import DATABASE_URL
from src.database import ensure_default_templates, get_engine, get_session_maker, init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate():
    engine = get_engine(DATABASE_URL)
    await init_db(engine)

    async with engine.begin() as conn:
        # Schedule: alliance_id
        result = await conn.execute(text("PRAGMA table_info(schedules)"))
        columns = {row[1] for row in result.fetchall()}

        if "alliance_id" not in columns:
            logger.info("Adding alliance_id column to schedules...")
            await conn.execute(text("ALTER TABLE schedules ADD COLUMN alliance_id INTEGER"))
        if "territory_id" not in columns:
            logger.info("Adding territory_id column to schedules...")
            await conn.execute(text("ALTER TABLE schedules ADD COLUMN territory_id INTEGER"))
        if "role_id" not in columns:
            logger.info("Adding role_id column to schedules...")
            await conn.execute(text("ALTER TABLE schedules ADD COLUMN role_id INTEGER"))

        # alliance_bindings created via init_db / metadata.create_all
        result = await conn.execute(
            text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='alliance_bindings'"
            )
        )
        if result.fetchone():
            logger.info("alliance_bindings table present")
        else:
            logger.warning("alliance_bindings table missing after init_db")

    SessionLocal = get_session_maker(engine)
    async with SessionLocal() as session:
        await ensure_default_templates(session)

    await engine.dispose()
    logger.info("Migration complete")


if __name__ == "__main__":
    try:
        asyncio.run(migrate())
    except Exception as e:
        logger.error("Migration failed: %s", e, exc_info=True)
        sys.exit(1)
