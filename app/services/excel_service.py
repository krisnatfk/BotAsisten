import os
import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime
from app.database.models import Receipt, Sheet, User
from app.config import settings

class ExcelService:
    @staticmethod
    def generate_excel(db: Session, user_id: int, scope: str, active_sheet_id: int = None) -> str:
        # Create exports directory
        os.makedirs(os.path.join(settings.STORAGE_PATH, "exports"), exist_ok=True)
        filename = f"Export_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = os.path.join(settings.STORAGE_PATH, "exports", filename)
        
        query = db.query(Receipt).filter(Receipt.user_id == user_id, Receipt.status == 'confirmed')
        
        if scope == 'active_sheet' and active_sheet_id:
            query = query.filter(Receipt.sheet_id == active_sheet_id)
            
        receipts = query.all()
        
        if not receipts:
            return None
            
        # Transform data for pandas
        data = []
        for r in receipts:
            sheet_name = r.sheet.name if r.sheet else "Unknown"
            
            # If receipt has items, expand them
            if r.items:
                for item in r.items:
                    data.append({
                        "Sheet": sheet_name,
                        "Tanggal": r.transaction_date.strftime('%Y-%m-%d') if r.transaction_date else "",
                        "Jam": r.transaction_time,
                        "Toko": r.store_name,
                        "Total Struk": r.total_amount,
                        "Item": item.item_name,
                        "Qty": item.qty,
                        "Harga Satuan": item.unit_price,
                        "Subtotal Item": item.subtotal
                    })
            else:
                data.append({
                        "Sheet": sheet_name,
                        "Tanggal": r.transaction_date.strftime('%Y-%m-%d') if r.transaction_date else "",
                        "Jam": r.transaction_time,
                        "Toko": r.store_name,
                        "Total Struk": r.total_amount,
                        "Item": "-",
                        "Qty": 0,
                        "Harga Satuan": 0,
                        "Subtotal Item": 0
                    })
        
        df = pd.DataFrame(data)
        
        # Write to Excel
        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            if scope == 'all_sheets':
                for sheet_name, group in df.groupby("Sheet"):
                    # Excel worksheet names cannot exceed 31 characters
                    safe_sheet_name = sheet_name[:31]
                    group.drop(columns=["Sheet"]).to_excel(writer, sheet_name=safe_sheet_name, index=False)
            else:
                df.drop(columns=["Sheet"]).to_excel(writer, sheet_name="Data Struk", index=False)
                
            # Add a Dashboard summary sheet
            summary_data = {
                "Total Pengeluaran": [df['Total Struk'].drop_duplicates().sum() if not df.empty else 0],
                "Jumlah Struk": [len(receipts)],
                "Rata-rata Pengeluaran": [(df['Total Struk'].drop_duplicates().sum() / len(receipts)) if receipts else 0]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name="Ringkasan", index=False)
            
        return filepath
