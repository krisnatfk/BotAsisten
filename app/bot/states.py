from aiogram.fsm.state import State, StatesGroup

class ScanState(StatesGroup):
    waiting_for_photo = State()
    waiting_for_confirmation = State()
    waiting_for_new_sheet_name = State()

class SheetState(StatesGroup):
    waiting_for_new_sheet_name = State()

class SettingsState(StatesGroup):
    waiting_for_api_key = State()
