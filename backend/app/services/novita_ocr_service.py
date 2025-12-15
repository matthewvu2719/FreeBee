"""
Novita AI OCR Service - PaddleOCR via OpenAI-compatible API
Much simpler than Baidu's API!
"""
from openai import OpenAI
import os
import base64
from typing import List
import uuid
from datetime import datetime
from app.models.ocr import OCRResult, OCRExtractedField
import re

class NovitaOCRService:
    """
    Novita AI OCR service using PaddleOCR model
    OpenAI-compatible API makes this super simple!
    """
    
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        """
        Initialize Novita AI OCR service
        
        Args:
            api_key: Novita API key (from env if not provided)
            base_url: Novita API base URL (from env if not provided)
            model: OCR model to use (from env if not provided)
        """
        self.api_key = api_key or os.getenv("NOVITA_API_KEY", "")
        self.base_url = base_url or os.getenv("NOVITA_BASE_URL", "https://api.novita.ai/openai")
        self.model = model or os.getenv("NOVITA_OCR_MODEL", "paddlepaddle/paddleocr-vl")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        self.processing_results = {}
    
    async def extract_text(self, file_data: bytes, filename: str) -> OCRResult:
        """Extract text from file (backwards compatibility)"""
        if filename.lower().endswith('.pdf'):
            return await self.process_pdf(file_data, filename)
        else:
            return await self.process_image(file_data, filename)
    
    async def process_image(self, image_data: bytes, filename: str) -> OCRResult:
        """
        Process image using Novita AI PaddleOCR
        
        This is MUCH simpler than Baidu's API!
        """
        document_id = str(uuid.uuid4())
        
        try:
            # Encode image to base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Create image URL for OpenAI format
            image_url = f"data:image/jpeg;base64,{image_base64}"
            
            # Call Novita AI with OpenAI-compatible format
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an OCR assistant. Extract all text from the image and identify structured information like titles, dates, times, and locations."
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {"url": image_url}
                            },
                            {
                                "type": "text",
                                "text": "Extract all text from this image. Then identify: 1) Title/Event name, 2) Day of week, 3) Start time, 4) End time, 5) Location/Room"
                            }
                        ]
                    }
                ],
                max_tokens=2048,
                temperature=0.1  # Low temperature for consistent extraction
            )
            
            # Extract text from response
            extracted_text = response.choices[0].message.content
            
            # Parse structured fields from the response
            fields = self._extract_fields_from_text(extracted_text)
            
            # Estimate confidence (Novita doesn't provide this directly)
            confidence = 0.85 if len(extracted_text) > 10 else 0.5
            
            result = OCRResult(
                document_id=document_id,
                extracted_text=extracted_text,
                confidence_score=confidence,
                identified_fields=fields,
                processing_timestamp=datetime.now()
            )
            
            self.processing_results[document_id] = result
            return result
            
        except Exception as e:
            print(f"Novita OCR Error: {str(e)}")
            result = OCRResult(
                document_id=document_id,
                extracted_text=f"Error processing image: {str(e)}",
                confidence_score=0.0,
                identified_fields=[],
                processing_timestamp=datetime.now()
            )
            self.processing_results[document_id] = result
            return result
    
    async def process_pdf(self, pdf_data: bytes, filename: str) -> OCRResult:
        """
        Process PDF using Novita AI
        
        Note: For PDFs, you might need to convert to images first
        or use a different endpoint if Novita supports PDF directly
        """
        document_id = str(uuid.uuid4())
        
        try:
            # For now, return a message about PDF support
            # You can implement PDF-to-image conversion here if needed
            result = OCRResult(
                document_id=document_id,
                extracted_text="PDF processing requires conversion to images. Please upload images instead.",
                confidence_score=0.0,
                identified_fields=[],
                processing_timestamp=datetime.now()
            )
            
            self.processing_results[document_id] = result
            return result
            
        except Exception as e:
            print(f"PDF OCR Error: {str(e)}")
            result = OCRResult(
                document_id=document_id,
                extracted_text=f"Error processing PDF: {str(e)}",
                confidence_score=0.0,
                identified_fields=[],
                processing_timestamp=datetime.now()
            )
            self.processing_results[document_id] = result
            return result
    
    def _extract_fields_from_text(self, text: str) -> List[OCRExtractedField]:
        """
        Extract structured fields from OCR text using pattern matching
        
        Looks for:
        - Title (first line or after "Title:")
        - Day of week
        - Time ranges
        - Location/Room numbers
        """
        fields = []
        lines = text.split('\n')
        
        # Extract title (look for "Title:" or use first substantial line)
        title_match = re.search(r'(?:Title|Event|Name):\s*(.+)', text, re.IGNORECASE)
        if title_match:
            fields.append(OCRExtractedField(
                field_name="title",
                value=title_match.group(1).strip(),
                confidence=0.9,
                bounding_box=[0, 0, 100, 20]
            ))
        elif lines and len(lines[0].strip()) > 3:
            fields.append(OCRExtractedField(
                field_name="title",
                value=lines[0].strip(),
                confidence=0.85,
                bounding_box=[0, 0, 100, 20]
            ))
        
        # Extract day of week
        days_pattern = r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b'
        day_match = re.search(days_pattern, text, re.IGNORECASE)
        if day_match:
            fields.append(OCRExtractedField(
                field_name="day",
                value=day_match.group(0),
                confidence=0.9,
                bounding_box=[0, 30, 80, 20]
            ))
        
        # Extract time patterns (e.g., "9:00 AM", "14:30", "2:00 PM")
        time_pattern = r'\b(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?\b'
        time_matches = list(re.finditer(time_pattern, text))
        
        if len(time_matches) >= 1:
            fields.append(OCRExtractedField(
                field_name="start_time",
                value=time_matches[0].group(0),
                confidence=0.85,
                bounding_box=[0, 50, 70, 20]
            ))
        
        if len(time_matches) >= 2:
            fields.append(OCRExtractedField(
                field_name="end_time",
                value=time_matches[1].group(0),
                confidence=0.85,
                bounding_box=[80, 50, 70, 20]
            ))
        
        # Extract location/room
        location_pattern = r'(?:Room|Building|Hall|Lab|Office|Location):\s*([A-Z0-9\s]+)'
        location_match = re.search(location_pattern, text, re.IGNORECASE)
        if location_match:
            fields.append(OCRExtractedField(
                field_name="location",
                value=location_match.group(1).strip(),
                confidence=0.80,
                bounding_box=[0, 70, 100, 20]
            ))
        
        return fields
    
    def get_processing_result(self, document_id: str) -> OCRResult:
        """Get previously processed result"""
        return self.processing_results.get(document_id)


# Global instance
novita_ocr_service = NovitaOCRService()
