from sqlalchemy.orm import Session
from app.database.models import User, Workbook, Sheet, Receipt, ReceiptItem
from datetime import datetime

def get_or_create_user(db: Session, tg_user):
    user = db.query(User).filter(User.telegram_user_id == str(tg_user.id)).first()
    if not user:
        user = User(
            telegram_user_id=str(tg_user.id),
            username=tg_user.username,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Create default workbook
        wb = Workbook(user_id=user.id, name="Default Workbook", is_default=True)
        db.add(wb)
        db.commit()
        db.refresh(wb)
        
        # Create default sheet
        now = datetime.now()
        month_names = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        sheet_name = f"{month_names[now.month]} {now.year}"
        
        sheet = Sheet(workbook_id=wb.id, user_id=user.id, name=sheet_name, month=now.month, year=now.year, is_active=True)
        db.add(sheet)
        db.commit()
        db.refresh(sheet)
        
        user.active_sheet_id = sheet.id
        db.commit()
        
    return user

def get_active_sheet(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if user and user.active_sheet_id:
        return db.query(Sheet).filter(Sheet.id == user.active_sheet_id).first()
    # Fallback to the latest sheet
    return db.query(Sheet).filter(Sheet.user_id == user_id).order_by(Sheet.id.desc()).first()

def create_sheet(db: Session, user_id: int, name: str):
    user = db.query(User).filter(User.id == user_id).first()
    wb = db.query(Workbook).filter(Workbook.user_id == user_id, Workbook.is_default == True).first()
    
    now = datetime.now()
    sheet = Sheet(workbook_id=wb.id, user_id=user.id, name=name, month=now.month, year=now.year, is_active=True)
    db.add(sheet)
    db.commit()
    db.refresh(sheet)
    
    user.active_sheet_id = sheet.id
    db.commit()
    return sheet

def save_receipt(db: Session, user_id: int, sheet_id: int, parsed_data: dict, image_path: str):
    wb_id = db.query(Sheet).filter(Sheet.id == sheet_id).first().workbook_id
    
    try:
        t_date = datetime.strptime(parsed_data.get('transaction_date', ''), '%Y-%m-%d')
    except:
        t_date = datetime.now()

    receipt = Receipt(
        user_id=user_id,
        workbook_id=wb_id,
        sheet_id=sheet_id,
        store_name=parsed_data.get('store_name', 'Unknown'),
        transaction_date=t_date,
        transaction_time=parsed_data.get('transaction_time', ''),
        total_amount=float(parsed_data.get('total_amount', 0)),
        image_path=image_path,
        raw_ocr_text=parsed_data.get('raw_ocr_text', ''),
        status='confirmed'
    )
    db.add(receipt)
    db.commit()
    db.refresh(receipt)
    
    items = parsed_data.get('items', [])
    for item in items:
        r_item = ReceiptItem(
            receipt_id=receipt.id,
            item_name=item.get('item_name', 'Item'),
            qty=float(item.get('qty', 1)),
            unit_price=float(item.get('unit_price', 0)),
            subtotal=float(item.get('subtotal', 0))
        )
        db.add(r_item)
    db.commit()
    return receipt
