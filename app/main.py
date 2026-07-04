import asyncio
import logging
from aiogram import Bot, Dispatcher
from app.config import settings
from app.bot.handlers import start, scan, export, report, sheets, api_settings

logging.basicConfig(level=logging.DEBUG)

async def main():
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(start.router)
    dp.include_router(scan.router)
    dp.include_router(export.router)
    dp.include_router(report.router)
    dp.include_router(sheets.router)
    dp.include_router(api_settings.router)
    
    print("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
