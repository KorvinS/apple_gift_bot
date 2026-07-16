"""
Общие фикстуры для тестов.
"""
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from database.database import Base
# Импорт моделей обязателен, чтобы они зарегистрировались в Base.metadata
import models  # noqa: F401


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    """In-memory SQLite сессия со всеми таблицами для каждого теста."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with maker() as s:
        yield s

    await engine.dispose()
