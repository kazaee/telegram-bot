import asyncio
from bot import bot, check_expirations
from datetime import datetime
import pytz  # اضافه کردن pytz برای مدیریت تایم‌زون

async def run_check():
    # تنظیم current_time با تایم‌زون UTC
    current_time = datetime.now(pytz.UTC)
    await check_expirations()

if __name__ == "__main__":
    asyncio.run(run_check())
