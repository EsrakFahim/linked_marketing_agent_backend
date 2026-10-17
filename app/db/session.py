from collections.abc import AsyncGenerator

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

# Normalize Neon PostgreSQL URLs for async SQLAlchemy.
database_url = make_url(settings.DATABASE_URL)

if database_url.drivername in ("postgresql", "postgres"):
    database_url = database_url.set(drivername="postgresql+asyncpg")

# Neon URLs commonly contain libpq-specific options.
query = dict(database_url.query)

if "sslmode" in query:
    query["ssl"] = query.pop("sslmode")

query.pop("channel_binding", None)

database_url = database_url.set(query=query)

engine = create_async_engine(
    database_url,
    echo=False,
    pool_pre_ping=True,
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
