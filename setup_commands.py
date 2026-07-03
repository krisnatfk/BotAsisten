import asyncio
from aiogram import Bot
from aiogram.types import BotCommand
from app.config import settings

async def setup_commands():
    bot = Bot(token=settings.BOT_TOKEN)
    
    # Hanya command /start saja sesuai permintaan
    commands = [
        BotCommand(command="start", description="Mulai bot & buka Menu Utama")
    ]
    
    await bot.set_my_commands(commands)
    print("Command menu berhasil diupdate ke /start saja!")
    await bot.session.close()

if __name__ == "__main__":
    asyncio.run(setup_commands())
