from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from utils.config import settings
from sqlalchemy.orm import DeclarativeBase


engine = create_async_engine(
    settings.DB_URL,
    connect_args={"statement_cache_size": 0, "prepared_statement_cache_size": 0}
)

SessionLocal = async_sessionmaker(engine)

class Base(DeclarativeBase):
    pass

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        await db.close()