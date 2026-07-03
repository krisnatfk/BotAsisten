from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_main_menu_kb() -> ReplyKeyboardMarkup:
    kb = [
        [KeyboardButton(text="📷 Scan Struk"), KeyboardButton(text="📊 Laporan")],
        [KeyboardButton(text="📁 Sheet Excel"), KeyboardButton(text="📄 Export")],
        [KeyboardButton(text="🧾 Riwayat Struk"), KeyboardButton(text="👤 Profile")],
        [KeyboardButton(text="🔑 Pengaturan API")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_scan_confirm_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📁 Simpan ke Sheet Aktif", callback_data="scan_save_active"))
    builder.row(InlineKeyboardButton(text="➕ Buat Sheet Baru", callback_data="scan_new_sheet"))
    builder.row(InlineKeyboardButton(text="❌ Batal", callback_data="scan_cancel"))
    return builder.as_markup()

def get_post_save_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📊 Download Excel", callback_data="export_excel_active"))
    builder.row(InlineKeyboardButton(text="📄 Download PDF", callback_data="export_pdf_active"))
    builder.row(InlineKeyboardButton(text="📈 Lihat Grafik", callback_data="report_this_month"))
    return builder.as_markup()

def get_export_format_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📊 Excel", callback_data="export_fmt_excel"))
    builder.row(InlineKeyboardButton(text="📄 PDF", callback_data="export_fmt_pdf"))
    return builder.as_markup()

def get_report_period_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📅 Hari Ini", callback_data="report_today"),
        InlineKeyboardButton(text="📆 Minggu Ini", callback_data="report_week")
    )
    builder.row(InlineKeyboardButton(text="🗓 Bulan Ini", callback_data="report_month"))
    return builder.as_markup()

def get_sheets_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📂 Lihat Semua Sheet", callback_data="sheets_list"))
    builder.row(InlineKeyboardButton(text="➕ Buat Sheet Baru", callback_data="sheets_new"))
    return builder.as_markup()

def get_api_settings_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⚙️ Set Gemini API Key", callback_data="api_set_key"))
    builder.row(InlineKeyboardButton(text="❌ Hapus API Key", callback_data="api_remove_key"))
    return builder.as_markup()
