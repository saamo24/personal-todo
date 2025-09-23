from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import Session, create_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings

# Create sync database engine (for backward compatibility)
engine = create_engine(settings.database_url, echo=True)

# Create async database engine
async_engine = create_async_engine(
    settings.async_database_url,
    pool_size=15,  # Increase the base pool size
    max_overflow=15,  # Allow extra connections if needed
    pool_timeout=30,  # Time to wait before raising TimeoutError
    pool_recycle=180,
)

async_session_maker = async_sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)


def get_session():
    """Get sync database session (for backward compatibility)."""
    with Session(engine) as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


async def get_async_session():
    """Get async database session."""
    async with async_session_maker() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


# Type aliases for dependency injection
DBSession = Annotated[Session, Depends(get_session)]
AsyncDBSession = Annotated[AsyncSession, Depends(get_async_session)]
