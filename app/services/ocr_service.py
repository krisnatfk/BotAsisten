import json
import base64
from io import BytesIO
from PIL import Image

class OCRService:
    @staticmethod
    async def extract_receipt_data(image_path: str) -> dict:
        # MVP: MOCK DATA
        # In the next sprint, we will replace this with actual Gemini 1.5 Flash API call
        # using the google-genai package
        
        return {
            "store_name": "Indomaret Mock",
            "transaction_date": "2026-07-03",
            "transaction_time": "19:25",
            "total_amount": 21000,
            "items": [
                {
                    "item_name": "Roti",
                    "qty": 2,
                    "unit_price": 8000,
                    "subtotal": 16000
                },
                {
                    "item_name": "Air Mineral",
                    "qty": 1,
                    "unit_price": 5000,
                    "subtotal": 5000
                }
            ],
            "raw_ocr_text": "Mocked OCR Response from LLM"
        }
