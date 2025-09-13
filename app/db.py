# app/db.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from contextlib import asynccontextmanager

# تنظیم URL دیتابیس با رمز درست (استفاده از %40 به جای @)
DATABASE_URL = "postgresql+asyncpg://vpnbot_user:%40Mir2020@localhost/vpnbot_db"

# موتور async
engine_async = create_async_engine(DATABASE_URL, echo=True)  # echo=True برای دیباگ
async_session_maker = async_sessionmaker(engine_async, expire_on_commit=False)

# پایه برای مدل‌ها
Base = declarative_base()

# تابع برای دریافت سشن async به صورت context manager
@asynccontextmanager
async def get_db():
    async with async_session_maker() as session:
        yield session
        await session.close()

# تابع برای دریافت موتور sync
def get_sync_engine():
    sync_url = DATABASE_URL.replace("+asyncpg", "")  # تبدیل به URL sync
    return create_engine(sync_url, echo=True)
