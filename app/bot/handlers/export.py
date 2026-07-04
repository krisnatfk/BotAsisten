from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from app.bot.keyboards import get_export_format_kb
from app.services.excel_service import ExcelService
from app.services.pdf_service import PDFService
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user, get_active_sheet

router = Router()

@router.message(F.text.regexp(r"(?i).*Export.*"))
async def cmd_export(message: Message):
    await message.answer("Pilih format file untuk di-export (Data Sheet Aktif):", reply_markup=get_export_format_kb())

@router.callback_query(F.data.startswith("export_fmt_"))
async def process_export_format(callback: CallbackQuery):
    await callback.answer()  # WAJIB untuk responsiveness di iPhone
    fmt = callback.data.split("_")[-1]

    db = SessionLocal()
    try:
        user = get_or_create_user(db, callback.from_user)
        active_sheet = get_active_sheet(db, user.id)
        sheet_id = active_sheet.id if active_sheet else None

        await callback.message.edit_text("⏳ Sedang men-generate file...")

        filepath = None
        if fmt == "excel":
            filepath = ExcelService.generate_excel(db, user.id, scope="active_sheet", active_sheet_id=sheet_id)
        elif fmt == "pdf":
            filepath = PDFService.generate_pdf(db, user.id, scope="active_sheet", active_sheet_id=sheet_id)

        if not filepath:
            await callback.message.edit_text("❌ Belum ada data struk yang bisa di-export pada sheet ini.")
            return

        file_obj = FSInputFile(filepath)
        await callback.message.answer_document(file_obj, caption=f"✅ Ini file {fmt.upper()} lu bos!")
        await callback.message.delete()

    except Exception as e:
        await callback.message.edit_text(f"❌ Terjadi kesalahan saat export: {str(e)}")
    finally:
        db.close()

# Callback from scan successful
@router.callback_query(F.data.startswith("export_excel_active"))
async def quick_export_excel(callback: CallbackQuery):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, callback.from_user)
        active_sheet = get_active_sheet(db, user.id)
        sheet_id = active_sheet.id if active_sheet else None
        
        await callback.message.answer("⏳ Men-generate Excel...")
        filepath = ExcelService.generate_excel(db, user.id, scope="active_sheet", active_sheet_id=sheet_id)
        
        if filepath:
            file_obj = FSInputFile(filepath)
            await callback.message.answer_document(file_obj, caption="📊 File Excel (Sheet Aktif)")
        else:
            await callback.message.answer("❌ Tidak ada data.")
    finally:
        db.close()
        await callback.answer()

@router.callback_query(F.data.startswith("export_pdf_active"))
async def quick_export_pdf(callback: CallbackQuery):
    db = SessionLocal()
    try:
        user = get_or_create_user(db, callback.from_user)
        active_sheet = get_active_sheet(db, user.id)
        sheet_id = active_sheet.id if active_sheet else None
        
        await callback.message.answer("⏳ Men-generate PDF...")
        filepath = PDFService.generate_pdf(db, user.id, scope="active_sheet", active_sheet_id=sheet_id)
        
        if filepath:
            file_obj = FSInputFile(filepath)
            await callback.message.answer_document(file_obj, caption="📄 File PDF (Sheet Aktif)")
        else:
            await callback.message.answer("❌ Tidak ada data.")
    finally:
        db.close()
        await callback.answer()
