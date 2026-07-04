import os
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import ScanState
from app.bot.keyboards import get_scan_confirm_kb, get_post_save_kb, get_main_menu_kb
from app.services.ocr_service import OCRService
from app.database.db import SessionLocal
from app.database.repositories import get_or_create_user, get_active_sheet, save_receipt, create_sheet
from app.config import settings
import logging

logger = logging.getLogger(__name__)
router = Router()

@router.message(Command("scan"))
@router.message(F.text.regexp(r"(?i).*Scan.*Struk.*"))
async def scan_start(message: Message, state: FSMContext):
    logger.info("Scan command triggered!")
    await message.answer(
        "Silakan kirim foto struk belanja kamu.\n"
        "Pastikan foto jelas, tidak blur, dan seluruh bagian struk terlihat."
    )
    await state.set_state(ScanState.waiting_for_photo)

@router.message(ScanState.waiting_for_photo)
async def process_photo(message: Message, state: FSMContext):
    file_id = None
    if message.photo:
        file_id = message.photo[-1].file_id
    elif message.document and message.document.mime_type and message.document.mime_type.startswith('image/'):
        file_id = message.document.file_id
        
    if not file_id:
        # Fallback to exit if they type /cancel or anything else
        if message.text and (message.text == "/cancel" or "cancel" in message.text.lower()):
            await state.clear()
            await message.answer("✅ Proses dibatalkan.")
            return
            
        await message.answer("❌ Tolong kirimkan foto/gambar struk (JPG/PNG), bukan teks. Atau ketik /cancel untuk membatalkan.")
        return
        
    logger.info("Photo/Image received for scanning!")
    msg = await message.answer("⏳ Struk sedang diproses (menggunakan Gemini AI)...")
    
    # Download photo
    file = await message.bot.get_file(file_id)
    
    # Prepare storage
    os.makedirs(os.path.join(settings.STORAGE_PATH, "receipts"), exist_ok=True)
    file_path = os.path.join(settings.STORAGE_PATH, "receipts", f"{file_id}.jpg")
    await message.bot.download_file(file.file_path, file_path)
    
    # Ambil API key milik user dari DB
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        user_api_key = user.gemini_api_key
    finally:
        db.close()
        
    try:
        # Process OCR with real Gemini Vision
        parsed_data, tokens_used = await OCRService.extract_receipt_data(file_path, user_api_key)
        
        # Catat penggunaan token
        db = SessionLocal()
        try:
            user = get_or_create_user(db, message.from_user)
            # Handle None case for total_tokens_used
            user.total_tokens_used = (user.total_tokens_used or 0) + tokens_used
            db.commit()
        finally:
            db.close()
            
    except Exception as e:
        await msg.edit_text(f"❌ **Gagal menganalisis struk:**\n{str(e)}\n\n_Pastikan API Key Anda valid di menu Pengaturan, lalu ulangi kirim foto._", parse_mode="Markdown")
        await state.clear()
        return

    # Save to FSM state temporarily
    await state.update_data(parsed_data=parsed_data, image_path=file_path)
    
    # Generate Preview
    items_str = "\n".join([f"{i+1}. {x['item_name']} - {x['qty']} x {x['unit_price']} = {x['subtotal']}" for i, x in enumerate(parsed_data.get('items', []))])
    
    preview = (
        "✅ **Struk berhasil dibaca.**\n\n"
        f"**Toko:** {parsed_data.get('store_name')}\n"
        f"**Tanggal:** {parsed_data.get('transaction_date')} {parsed_data.get('transaction_time', '')}\n"
        f"**Total:** Rp {(parsed_data.get('total_amount') or 0):,.0f}\n"
        f"**Jumlah Item:** {len(parsed_data.get('items', []))}\n\n"
        f"**Item:**\n{items_str}\n\n"
        "Data ini mau disimpan ke mana?"
    )
    
    await msg.edit_text(preview, reply_markup=get_scan_confirm_kb(), parse_mode="Markdown")
    await state.set_state(ScanState.waiting_for_confirmation)

@router.callback_query(F.data == "scan_save_active", ScanState.waiting_for_confirmation)
async def confirm_save_active(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # WAJIB untuk responsiveness di iPhone
    data = await state.get_data()
    db = SessionLocal()
    try:
        user = get_or_create_user(db, callback.from_user)
        sheet = get_active_sheet(db, user.id)

        save_receipt(db, user.id, sheet.id, data['parsed_data'], data['image_path'])

        await callback.message.edit_text(f"✅ Data berhasil disimpan ke Sheet: **{sheet.name}**", parse_mode="Markdown", reply_markup=get_post_save_kb())
        await state.clear()
    finally:
        db.close()

@router.callback_query(F.data == "scan_new_sheet", ScanState.waiting_for_confirmation)
async def prompt_new_sheet(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # WAJIB untuk responsiveness di iPhone
    await callback.message.edit_text("Ketikkan nama sheet baru (misal: Belanja Kantor Juli):")
    await state.set_state(ScanState.waiting_for_new_sheet_name)

@router.message(ScanState.waiting_for_new_sheet_name, F.text)
async def process_new_sheet_save(message: Message, state: FSMContext):
    sheet_name = message.text.strip()
    data = await state.get_data()
    db = SessionLocal()
    try:
        user = get_or_create_user(db, message.from_user)
        sheet = create_sheet(db, user.id, sheet_name)
        save_receipt(db, user.id, sheet.id, data['parsed_data'], data['image_path'])
        
        await message.answer(f"✅ Sheet baru dibuat dan data berhasil disimpan ke Sheet: **{sheet.name}**", parse_mode="Markdown", reply_markup=get_post_save_kb())
        await state.clear()
    finally:
        db.close()

@router.callback_query(F.data == "scan_cancel", ScanState.waiting_for_confirmation)
async def cancel_scan(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # WAJIB untuk responsiveness di iPhone
    await callback.message.edit_text("❌ Proses dibatalkan.")
    await state.clear()
