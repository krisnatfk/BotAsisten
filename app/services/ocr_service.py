import json
import base64
from io import BytesIO
from PIL import Image
from google import genai
from google.genai import types
from pydantic import BaseModel
from app.config import settings

# Structured output definitions for Gemini
class ReceiptItemModel(BaseModel):
    item_name: str
    qty: float
    unit_price: float
    subtotal: float

class ReceiptResponseModel(BaseModel):
    store_name: str
    transaction_date: str # YYYY-MM-DD
    transaction_time: str # HH:MM
    total_amount: float
    items: list[ReceiptItemModel]

class OCRService:
    @staticmethod
    async def extract_receipt_data(image_path: str, user_api_key: str = None) -> tuple[dict, int]:
        # Gunakan API key user jika ada, jika tidak fallback ke env API key
        api_key = user_api_key if user_api_key else settings.GEMINI_API_KEY
        
        if not api_key:
            raise ValueError("Tidak ada Gemini API Key yang tersedia. Silakan atur di menu 🔑 Pengaturan API.")
            
        client = genai.Client(api_key=api_key)
        
        # Open image
        img = Image.open(image_path)
        
        prompt = '''
        Analisis foto struk/nota belanja ini. 
        Ekstrak informasi berikut dengan akurat:
        1. Nama toko (store_name)
        2. Tanggal transaksi (transaction_date) dalam format YYYY-MM-DD
        3. Waktu transaksi (transaction_time) dalam format HH:MM
        4. Total pembayaran (total_amount)
        5. Daftar barang yang dibeli beserta kuantitas, harga satuan, dan subtotal (items).
        Jika ada data yang tidak terbaca, kosongkan atau isi dengan 0.
        '''
        
        try:
            # Gunakan Gemini 1.5 Flash yang murah dan cepat untuk vision
            response = client.models.generate_content(
                model='gemini-1.5-flash',
                contents=[prompt, img],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ReceiptResponseModel,
                    temperature=0.1 # Rendah agar tidak halusinasi
                ),
            )
            
            # Hitung usage
            tokens_used = 0
            if hasattr(response, 'usage_metadata') and response.usage_metadata:
                tokens_used = response.usage_metadata.total_token_count
                
            parsed_data = json.loads(response.text)
            parsed_data['raw_ocr_text'] = response.text
            
            return parsed_data, tokens_used
            
        except Exception as e:
            raise Exception(f"Gagal membaca struk: {str(e)}")
