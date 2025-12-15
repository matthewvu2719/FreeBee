"""
PaddleOCR API Service - Real implementation using hosted API
"""
import httpx
import base64
from typing import List, Dict, Any
import uuid
from datetime import datetime
from app.models.ocr import OCRResult, OCRExtractedField
import os
import re

class PaddleOCRService:
    """
    PaddleOCR service using hosted API
    Easily replaceable with other OCR services
    """
    
    def __init__(self, api_key: str = None, api_url: str = None):
        """
        Initialize PaddleOCR service
        
        Args:
            api_key: API key for authentication (from env if not provided)
            api_url: Base URL for PaddleOCR API (from env if not provided)
        """
        self.api_key = api_key or os.getenv("PADDLEOCR_API_KEY", "")
        self.api_url = api_url or os.getenv("PADDLEOCR_API_URL", "https://aip.baidubce.com/rest/2.0/ocr/v1")
        self.access_token = None
        self.processing_results = {}
        
        # Baidu OCR uses access token authentication
        self.client_id = os.getenv("BAIDU_API_KEY", "")
        self.client_secret = os.getenv("BAIDU_SECRET_KEY", "")
    
    async def _get_access_token(self) -> str:
        """Get Baidu access token for API authentication"""
        if self.access_token:
            return self.access_token
        
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, params=params)
            response.raise_for_status()
            data = response.json()
            self.access_token = data.get("access_token")
            return self.access_token
    
    async def extract_text(self, file_data: bytes, filename: str) -> OCRResult:
        """
        Extract text from file using PaddleOCR API
        
        Args:
            file_data: Binary file data
            filename: Original filename
            
        Returns:
            OCRResult with extracted text and fields
        """
        if filename.lower().endswith('.pdf'):
            return await self.process_pdf(file_data, filename)
        else:
            return await self.process_image(file_data, filename)
    
    async def process_image(self, image_data: bytes, filename: str) -> OCRResult:
        """
        Process image using Baidu OCR API (PaddleOCR backend)
        
        API Docs: https://ai.baidu.com/ai-doc/OCR/zk3h7xz52
        """
        document_id = str(uuid.uuid4())
        
        try:
            # Get access token
            access_token = await self._get_access_token()
            
            # Encode image to base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Call Baidu General OCR API
            url = f"{self.api_url}/general_basic"
            params = {"access_token": access_token}
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            data = {
                "image": image_base64,
                "language_type": "ENG",  # English + numbers
                "detect_direction": "true"
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, params=params, headers=headers, data=data)
                response.raise_for_status()
                result_data = response.json()
            
            # Parse OCR results
            extracted_text = ""
            fields = []
            
            if "words_result" in result_data:
                words_results = result_data["words_result"]
                
                # Combine all text
                extracted_text = "\n".join([item["words"] for item in words_results])
                
                # Extract structured fields using pattern matching
                fields = self._extract_fields_from_text(extracted_text, words_results)
            
            # Calculate average confidence
            confidence = result_data.get("words_result_num", 0) / max(len(extracted_text.split()), 1)
            confidence = min(confidence, 1.0)
            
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
            # Fallback to basic result on error
            print(f"OCR API Error: {str(e)}")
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
        Process PDF using Baidu OCR API
        
        Note: Baidu OCR requires PDF to be converted to images first
        For production, consider using pdf2image library
        """
        document_id = str(uuid.uuid4())
        
        try:
            # Get access token
            access_token = await self._get_access_token()
            
            # Encode PDF to base64
            pdf_base64 = base64.b64encode(pdf_data).decode('utf-8')
            
            # Call Baidu PDF OCR API
            url = f"{self.api_url}/pdf"
            params = {"access_token": access_token}
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
            data = {
                "pdf_file": pdf_base64,
                "language_type": "ENG"
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, params=params, headers=headers, data=data)
                response.raise_for_status()
                result_data = response.json()
            
            # Parse results similar to image processing
            extracted_text = ""
            fields = []
            
            if "words_result" in result_data:
                words_results = result_data["words_result"]
                extracted_text = "\n".join([item["words"] for item in words_results])
                fields = self._extract_fields_from_text(extracted_text, words_results)
            
            confidence = result_data.get("words_result_num", 0) / max(len(extracted_text.split()), 1)
            confidence = min(confidence, 1.0)
            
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
    
    def _extract_fields_from_text(self, text: str, words_results: List[Dict]) -> List[OCRExtractedField]:
        """
        Extract structured fields from OCR text using pattern matching
        
        Looks for:
        - Title (first line or largest text)
        - Day of week
        - Time ranges
        - Location/Room numbers
        """
        fields = []
        lines = text.split('\n')
        
        # Extract title (usually first non-empty line)
        if lines:
            title = lines[0].strip()
            if title:
                fields.append(OCRExtractedField(
                    field_name="title",
                    value=title,
                    confidence=0.9,
                    bounding_box=[0, 0, 100, 20]
                ))
        
        # Extract day of week
        days_pattern = r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b'
        day_match = re.search(days_pattern, text, re.IGNORECASE)
        if day_match:
            fields.append(OCRExtractedField(
                field_name="day",
                value=day_match.group(0),
                confidence=0.85,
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
        
        # Extract location/room (look for "Room", "Building", etc.)
        location_pattern = r'(Room|Building|Hall|Lab|Office)\s+([A-Z0-9]+)'
        location_match = re.search(location_pattern, text, re.IGNORECASE)
        if location_match:
            fields.append(OCRExtractedField(
                field_name="location",
                value=location_match.group(0),
                confidence=0.80,
                bounding_box=[0, 70, 100, 20]
            ))
        
        return fields
    
    def get_processing_result(self, document_id: str) -> OCRResult:
        """Get previously processed result"""
        return self.processing_results.get(document_id)


# Global instance
paddleocr_service = PaddleOCRService()
