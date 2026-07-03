import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from sqlalchemy.orm import Session
from app.database.models import Receipt
from app.config import settings

class PDFService:
    @staticmethod
    def generate_pdf(db: Session, user_id: int, scope: str, active_sheet_id: int = None) -> str:
        os.makedirs(os.path.join(settings.STORAGE_PATH, "exports"), exist_ok=True)
        filename = f"Laporan_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(settings.STORAGE_PATH, "exports", filename)
        
        query = db.query(Receipt).filter(Receipt.user_id == user_id, Receipt.status == 'confirmed')
        if scope == 'active_sheet' and active_sheet_id:
            query = query.filter(Receipt.sheet_id == active_sheet_id)
            
        receipts = query.all()
        if not receipts:
            return None
            
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        elements.append(Paragraph("Laporan Pengeluaran", styles['Title']))
        elements.append(Spacer(1, 12))
        
        total_amount = sum(r.total_amount for r in receipts)
        elements.append(Paragraph(f"Total Pengeluaran: Rp {total_amount:,.0f}", styles['Normal']))
        elements.append(Paragraph(f"Jumlah Struk: {len(receipts)}", styles['Normal']))
        elements.append(Spacer(1, 12))
        
        # Table Data
        data = [['Tanggal', 'Toko', 'Total (Rp)']]
        for r in receipts:
            date_str = r.transaction_date.strftime('%Y-%m-%d') if r.transaction_date else '-'
            data.append([date_str, r.store_name, f"{r.total_amount:,.0f}"])
            
        t = Table(data, colWidths=[100, 200, 150])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black)
        ]))
        
        elements.append(t)
        doc.build(elements)
        
        return filepath
