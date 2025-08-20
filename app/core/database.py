"""
Database Configuration for Soul Sync

Handles PostgreSQL connection setup, session management, and database initialization.
"""

import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.models import Base
from app.core.config import settings

# Database URLs
DATABASE_URL = settings.DATABASE_URL
DATABASE_SYNC_URL = settings.DATABASE_SYNC_URL

# Create async engine for FastAPI
async_engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Disable SQL echo by default
    pool_pre_ping=True,
    pool_recycle=300,
)

# Create sync engine for Alembic migrations
sync_engine = create_engine(
    DATABASE_SYNC_URL,
    echo=False,  # Disable SQL echo by default
    pool_pre_ping=True,
    pool_recycle=300,
)

# Session factories
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

SyncSessionLocal = sessionmaker(
    sync_engine,
    autocommit=False,
    autoflush=False,
)


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get async database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_sync_db():
    """Dependency to get sync database session (for migrations)"""
    db = SyncSessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    """Initialize database tables"""
    async with async_engine.begin() as conn:
        # Import all models to ensure they're registered
        from app.models import (
            User, UserProfile, SpiritualAssessment,
            AIInteraction, AIResponse,
            Progress, Milestone, Session,
            MeditationSession, JournalEntry, DivinationReading
        )
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connections"""
    await async_engine.dispose()
    sync_engine.dispose()


# Database health check
async def check_db_health() -> bool:
    """Check if database is accessible"""
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
