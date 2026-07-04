import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from app.config import settings
from app.bot.handlers import start, scan, export, report, sheets, api_settings

logging.basicConfig(level=logging.DEBUG)

async def set_bot_commands(bot: Bot):
    """Register bot commands for autocomplete in Telegram"""
    commands = [
        BotCommand(command="start", description="🚀 Mulai bot & lihat menu utama"),
        BotCommand(command="scan", description="📸 Scan foto struk belanja"),
        BotCommand(command="api", description="🔑 Pengaturan API Key Gemini"),
        BotCommand(command="cancel", description="❌ Batalkan proses saat ini"),
    ]
    await bot.set_my_commands(commands)

async def main():
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(scan.router)
    dp.include_router(export.router)
    dp.include_router(report.router)
    dp.include_router(sheets.router)
    dp.include_router(api_settings.router)

    # Set bot commands for autocomplete
    await set_bot_commands(bot)

    print("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
