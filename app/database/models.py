from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    telegram_user_id = Column(String, unique=True, index=True)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    language = Column(String, default='id')
    currency = Column(String, default='IDR')
    active_sheet_id = Column(Integer, nullable=True)
    gemini_api_key = Column(String, nullable=True)
    total_tokens_used = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    workbooks = relationship("Workbook", back_populates="user")
    sheets = relationship("Sheet", back_populates="user")
    receipts = relationship("Receipt", back_populates="user")

class Workbook(Base):
    __tablename__ = 'workbooks'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="workbooks")
    sheets = relationship("Sheet", back_populates="workbook")

class Sheet(Base):
    __tablename__ = 'sheets'
    id = Column(Integer, primary_key=True, index=True)
    workbook_id = Column(Integer, ForeignKey('workbooks.id'))
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String)
    description = Column(String, nullable=True)
    month = Column(Integer)
    year = Column(Integer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    workbook = relationship("Workbook", back_populates="sheets")
    user = relationship("User", back_populates="sheets")
    receipts = relationship("Receipt", back_populates="sheet")

class Receipt(Base):
    __tablename__ = 'receipts'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    workbook_id = Column(Integer, ForeignKey('workbooks.id'))
    sheet_id = Column(Integer, ForeignKey('sheets.id'))
    store_name = Column(String, nullable=True)
    transaction_date = Column(DateTime, nullable=True)
    transaction_time = Column(String, nullable=True)
    total_amount = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    service_charge = Column(Float, default=0.0)
    payment_method = Column(String, nullable=True)
    image_path = Column(String, nullable=True)
    raw_ocr_text = Column(Text, nullable=True)
    parser_confidence = Column(Float, nullable=True)
    status = Column(String, default="pending_confirmation") # pending_confirmation, confirmed, edited, deleted
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="receipts")
    sheet = relationship("Sheet", back_populates="receipts")
    items = relationship("ReceiptItem", back_populates="receipt", cascade="all, delete-orphan")

class ReceiptItem(Base):
    __tablename__ = 'receipt_items'
    id = Column(Integer, primary_key=True, index=True)
    receipt_id = Column(Integer, ForeignKey('receipts.id'))
    item_name = Column(String)
    category = Column(String, nullable=True)
    qty = Column(Float, default=1.0)
    unit_price = Column(Float, default=0.0)
    subtotal = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    receipt = relationship("Receipt", back_populates="items")

class Export(Base):
    __tablename__ = 'exports'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    export_type = Column(String) # excel, pdf
    scope = Column(String) # active_sheet, all_sheets, this_month, custom
    file_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Category(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String)
    color = Column(String, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
