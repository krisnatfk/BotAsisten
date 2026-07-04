from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user, get_active_sheet
from app.database.models import Sheet, Receipt

router = Router()

@router.message(F.text.regexp(r"(?i).*Sheet.*Excel.*"))
async def cmd_sheets(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        active_sheet = get_active_sheet(db, user.id)
        
        sheets = db.query(Sheet).filter(Sheet.user_id == user.id).all()
        sheet_list_str = "\n".join([f"- {s.name} {'(✅ Aktif)' if active_sheet and s.id == active_sheet.id else ''}" for s in sheets])
        
        text = f"📁 **Daftar Sheet Anda:**\n\n{sheet_list_str}"
        await message.answer(text, parse_mode="Markdown")
    finally:
        db.close()

@router.message(F.text.regexp(r"(?i).*Riwayat.*"))
async def cmd_history(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        receipts = db.query(Receipt).filter(Receipt.user_id == user.id, Receipt.status == 'confirmed').order_by(Receipt.id.desc()).limit(10).all()
        
        if not receipts:
            await message.answer("Belum ada struk yang dicatat.")
            return
            
        history_str = "\n\n".join([
            f"🛒 **{r.store_name}**\n"
            f"📅 {r.transaction_date.strftime('%d %b %Y') if r.transaction_date else '-'} | 💰 Rp {(r.total_amount or 0):,.0f}"
            for r in receipts
        ])
        
        await message.answer(f"🧾 **10 Struk Terakhir:**\n\n{history_str}", parse_mode="Markdown")
    finally:
        db.close()
        
@router.message(F.text.regexp(r"(?i)(.*Profile.*|.*Profil.*)"))
async def cmd_profile(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        sheets_count = db.query(Sheet).filter(Sheet.user_id == user.id).count()
        receipts_count = db.query(Receipt).filter(Receipt.user_id == user.id).count()
        
        api_status = "✅ Tersambung" if user.gemini_api_key else "❌ Belum diset (Menggunakan sistem default terbatas)"
        
        profile_str = (
            "👤 **Profil Pengguna**\n\n"
            f"**Nama:** {user.first_name} {user.last_name or ''}\n"
            f"**ID Telegram:** {user.telegram_user_id}\n"
            f"**Total Sheet:** {sheets_count}\n"
            f"**Total Struk:** {receipts_count}\n\n"
            f"🔑 **Gemini API:** {api_status}\n"
            f"⚡ **Tokens Terpakai:** {(user.total_tokens_used or 0):,.0f} tokens\n"
            "_💡 Set API Key sendiri agar tidak ada limit pembacaan struk._"
        )
        await message.answer(profile_str, parse_mode="Markdown")
    finally:
        db.close()
