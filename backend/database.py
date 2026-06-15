"""database.py — 数据库连接管理

SQLAlchemy async engine + session factory。
支持 SQLite（开发，aiosqlite）和 PostgreSQL（生产，psycopg）双模式。
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from .config import settings

# ── Engine ──
# SQLite: sqlite+aiosqlite:///...
# PostgreSQL: postgresql+psycopg://...
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
)

# ── Session Factory ──
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入: 获取数据库会话"""
    async with async_session() as session:
        yield session


async def init_db() -> None:
    """初始化数据库表（开发环境自动建表）"""
    from .models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
