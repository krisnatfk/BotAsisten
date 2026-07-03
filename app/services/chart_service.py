import os
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
from app.database.models import Receipt
from app.config import settings
import matplotlib
# Use non-interactive backend
matplotlib.use('Agg')

class ChartService:
    @staticmethod
    def generate_chart(db: Session, user_id: int) -> str:
        os.makedirs(os.path.join(settings.STORAGE_PATH, "charts"), exist_ok=True)
        filename = f"Chart_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(settings.STORAGE_PATH, "charts", filename)
        
        receipts = db.query(Receipt).filter(Receipt.user_id == user_id, Receipt.status == 'confirmed').all()
        if not receipts:
            return None
            
        data = []
        for r in receipts:
            if r.transaction_date:
                data.append({
                    "Date": r.transaction_date.strftime('%Y-%m-%d'),
                    "Total": r.total_amount
                })
                
        if not data:
            return None
            
        df = pd.DataFrame(data)
        daily_total = df.groupby('Date')['Total'].sum().reset_index()
        
        plt.figure(figsize=(10, 6))
        plt.bar(daily_total['Date'], daily_total['Total'], color='skyblue')
        plt.title('Pengeluaran Harian')
        plt.xlabel('Tanggal')
        plt.ylabel('Total (Rp)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        plt.savefig(filepath)
        plt.close()
        
        return filepath
