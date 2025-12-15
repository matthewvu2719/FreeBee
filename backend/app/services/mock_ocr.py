"""
Mock OCR service for development without PaddleOCR dependency
"""
from typing import List, Dict, Any
import uuid
from datetime import datetime
from app.models.ocr import OCRResult, OCRExtractedField

class MockOCRService:
    """Mock OCR service that simulates PaddleOCR functionality"""
    
    def __init__(self):
        self.processing_results = {}
    
    async def extract_text(self, file_data: bytes, filename: str) -> OCRResult:
        """Extract text from file (backwards compatibility)"""
        return await self.process_image(file_data, filename)
    
    async def process_image(self, image_data: bytes, filename: str) -> OCRResult:
        """
        Mock image processing that returns simulated OCR results
        """
        document_id = str(uuid.uuid4())
        
        # Simulate different types of documents based on filename
        if "schedule" in filename.lower() or "timetable" in filename.lower():
            extracted_text = "Math Class\nMonday 9:00 AM - 10:30 AM\nRoom 101\nProfessor Smith"
            fields = [
                OCRExtractedField(
                    field_name="title",
                    value="Math Class",
                    confidence=0.95,
                    bounding_box=[10, 20, 100, 30]
                ),
                OCRExtractedField(
                    field_name="day",
                    value="Monday",
                    confidence=0.90,
                    bounding_box=[10, 50, 80, 20]
                ),
                OCRExtractedField(
                    field_name="start_time",
                    value="9:00 AM",
                    confidence=0.88,
                    bounding_box=[90, 50, 60, 20]
                ),
                OCRExtractedField(
                    field_name="end_time",
                    value="10:30 AM",
                    confidence=0.87,
                    bounding_box=[160, 50, 70, 20]
                ),
                OCRExtractedField(
                    field_name="location",
                    value="Room 101",
                    confidence=0.85,
                    bounding_box=[10, 80, 80, 20]
                )
            ]
            confidence = 0.89
        elif "event" in filename.lower() or "flyer" in filename.lower():
            extracted_text = "Study Group Session\nWednesday 2:00 PM - 4:00 PM\nLibrary Conference Room"
            fields = [
                OCRExtractedField(
                    field_name="title",
                    value="Study Group Session",
                    confidence=0.92,
                    bounding_box=[15, 25, 150, 35]
                ),
                OCRExtractedField(
                    field_name="day",
                    value="Wednesday",
                    confidence=0.88,
                    bounding_box=[15, 65, 90, 25]
                ),
                OCRExtractedField(
                    field_name="start_time",
                    value="2:00 PM",
                    confidence=0.85,
                    bounding_box=[110, 65, 65, 25]
                ),
                OCRExtractedField(
                    field_name="end_time",
                    value="4:00 PM",
                    confidence=0.84,
                    bounding_box=[180, 65, 65, 25]
                )
            ]
            confidence = 0.87
        else:
            # Generic document
            extracted_text = "Sample Document\nSome text content\nDate: Today"
            fields = [
                OCRExtractedField(
                    field_name="title",
                    value="Sample Document",
                    confidence=0.75,
                    bounding_box=[10, 10, 120, 25]
                )
            ]
            confidence = 0.75
        
        result = OCRResult(
            document_id=document_id,
            extracted_text=extracted_text,
            confidence_score=confidence,
            identified_fields=fields,
            processing_timestamp=datetime.now()
        )
        
        self.processing_results[document_id] = result
        return result
    
    async def process_pdf(self, pdf_data: bytes, filename: str) -> OCRResult:
        """
        Mock PDF processing
        """
        # For now, treat PDFs similar to images
        return await self.process_image(pdf_data, filename)
    
    def get_processing_result(self, document_id: str) -> OCRResult:
        """
        Get previously processed result
        """
        return self.processing_results.get(document_id)

# Global instance
mock_ocr_service = MockOCRService()