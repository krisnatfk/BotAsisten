import json
from PIL import Image
import google.generativeai as genai
from pydantic import BaseModel
from app.config import settings

class OCRService:
    @staticmethod
    async def extract_receipt_data(image_path: str, user_api_key: str = None) -> tuple[dict, int]:
        # Gunakan API key user jika ada, jika tidak fallback ke env API key
        api_key = user_api_key if user_api_key else settings.GEMINI_API_KEY
        
        if not api_key:
            raise ValueError("Tidak ada Gemini API Key yang tersedia. Silakan atur di menu 🔑 Pengaturan API.")
            
        genai.configure(api_key=api_key)
        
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
        
        WAJIB KEMBALIKAN HANYA FORMAT JSON STRICT (jangan tambahkan markdown ```json atau apapun, kembalikan json mentah):
        {
          "store_name": "string",
          "transaction_date": "YYYY-MM-DD",
          "transaction_time": "HH:MM",
          "total_amount": number,
          "items": [
             {"item_name": "string", "qty": number, "unit_price": number, "subtotal": number}
          ]
        }
        '''
        
        try:
            # Gunakan gemini-2.5-flash (stable, released June 2025)
            # Semua model Gemini 2.0+ adalah multimodal dan support vision by default
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(
                [prompt, img],
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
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
