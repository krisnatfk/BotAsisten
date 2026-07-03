from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user
from app.bot.keyboards import get_main_menu_kb

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        
        welcome_text = (
            f"Halo {message.from_user.first_name} 👋\n"
            "Saya adalah bot pencatat struk otomatis. "
            "Kirim foto struk belanja kamu, lalu saya akan membaca data struk dan menyimpannya ke Excel/PDF.\n\n"
            "Silakan pilih menu di bawah ini:"
        )
        await message.answer(welcome_text, reply_markup=get_main_menu_kb())
    finally:
        db.close()
