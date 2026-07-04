from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from app.services.chart_service import ChartService
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user
from sqlalchemy import func
from app.database.models import Receipt

router = Router()

@router.message(F.text.contains("Laporan"))
async def cmd_report(message: Message):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        
        # Simple summary for MVP
        total_pengeluaran = db.query(func.sum(Receipt.total_amount)).filter(Receipt.user_id == user.id, Receipt.status == 'confirmed').scalar() or 0
        jumlah_struk = db.query(Receipt).filter(Receipt.user_id == user.id, Receipt.status == 'confirmed').count()
        
        summary = (
            "📊 **Laporan Pengeluaran Total**\n\n"
            f"💰 **Total:** Rp {total_pengeluaran:,.0f}\n"
            f"🧾 **Jumlah Struk:** {jumlah_struk}\n\n"
            "⏳ *Sedang menyiapkan grafik...*"
        )
        msg = await message.answer(summary, parse_mode="Markdown")
        
        # Generate chart
        filepath = ChartService.generate_chart(db, user.id)
        if filepath:
            photo = FSInputFile(filepath)
            await message.answer_photo(photo, caption="📈 Grafik Pengeluaran Harian")
        
        await msg.edit_text(summary.replace("⏳ *Sedang menyiapkan grafik...*", ""))
            
    finally:
        db.close()

# Callback from scan successful
@router.callback_query(F.data == "report_this_month")
async def quick_report(callback: CallbackQuery):
    await cmd_report(callback.message)
    await callback.answer()
