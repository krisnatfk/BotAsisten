from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import SettingsState
from app.bot.keyboards import get_api_settings_kb
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user

router = Router()

@router.message(F.text == "🔑 Pengaturan API")
async def cmd_api_settings(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        api_status = "Tersambung (****" + user.gemini_api_key[-4:] + ")" if user.gemini_api_key else "Belum Diset"
        
        text = (
            "🤖 **Pengaturan AI (Gemini 1.5 Flash)**\n\n"
            "Bot ini menggunakan kecerdasan buatan Google Gemini untuk membaca struk secara otomatis dan cerdas.\n\n"
            f"**Status API Key Anda:** {api_status}\n"
            f"**Tokens Terpakai:** {user.total_tokens_used:,.0f} tokens\n\n"
            "Jika Anda menggunakan API Key sendiri, Anda akan mendapatkan batas penggunaan yang jauh lebih besar dari Google (gratis hingga jutaan token per bulan)."
        )
        await message.answer(text, reply_markup=get_api_settings_kb(), parse_mode="Markdown")
    finally:
        db.close()

@router.callback_query(F.data == "api_set_key")
async def process_set_key(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🔑 **Masukkan Google Gemini API Key Anda:**\n\n"
        "_(Ketik dan kirimkan API Key Anda sekarang, atau ketik /cancel untuk batal)_",
        parse_mode="Markdown"
    )
    await state.set_state(SettingsState.waiting_for_api_key)

@router.message(SettingsState.waiting_for_api_key, F.text)
async def process_receive_api_key(message: Message, state: FSMContext):
    api_key = message.text.strip()
    
    if not api_key.startswith("AIza"):
        await message.answer("❌ Format API Key salah. API Key Gemini biasanya diawali dengan 'AIza'. Silakan kirim ulang atau /cancel.")
        return
        
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        user.gemini_api_key = api_key
        db.commit()
        
        # Hapus pesan yang mengandung token demi keamanan
        try:
            await message.delete()
        except:
            pass
            
        await message.answer(
            "✅ **API Key berhasil disimpan!**\n\n"
            "Sekarang bot akan menggunakan API Key Anda untuk membaca struk. Pesan Anda yang berisi token telah dihapus demi keamanan.",
            parse_mode="Markdown"
        )
        await state.clear()
    finally:
        db.close()

@router.callback_query(F.data == "api_remove_key")
async def process_remove_key(callback: CallbackQuery):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, callback.from_user)
        user.gemini_api_key = None
        db.commit()
        
        await callback.message.edit_text("✅ API Key telah dihapus dari sistem kami.")
    finally:
        db.close()
