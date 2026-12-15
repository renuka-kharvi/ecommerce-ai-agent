from sqlalchemy.ext.asyncio import create_async_engine
from src.config import config_setting
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator

engine=create_async_engine(
    config_setting.DATABASE_URL,
    echo=True,
    future=True
)

Session_maker=sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

from typing import AsyncGenerator

async def get_db_session()->AsyncGenerator[AsyncSession,None]:
    async with Session_maker() as session:
        yield session