from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncSession
from sqlalchemy.orm import sessionmaker

from .config import Settings

settings = Settings()

# Engine
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
)

# Session factory
async_session_factory = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    future=True,
)

# Base for models - imported from app.models.base to ensure
# all models and the engine share the same Base instance
from app.models.base import Base  # noqa: F401

# Dependency to get session
async def get_db() -> AsyncSession:
    async with async_session_factory() as session:
        yield session