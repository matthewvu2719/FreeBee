"""
OCR Router for document processing
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from ..services.service_factory import get_ocr_service
from ..models.base import EventType
from ..models.timeblock import TimeBlock
from datetime import datetime, timedelta

router = APIRouter(prefix="/ocr", tags=["ocr"])

from pydantic import BaseModel
from typing import Dict, Any

class OCRConfirmation(BaseModel):
    document_id: str
    confirmed_fields: Dict[str, Any]

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    event_type: str = Form(...)
):
    """
    Upload and process a document with OCR
    User specifies event type BEFORE OCR processing
    
    Form Parameters:
    - file: Image or PDF file
    - event_type: "obligation" or "free_activity"
    """
    try:
        # Get OCR service (mock or real based on config)
        ocr_service = get_ocr_service()
        
        # Validate event type
        if event_type not in ["obligation", "free_activity"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="event_type must be 'obligation' or 'free_activity'"
            )
        
        # Validate file type
        if not file.content_type or not (
            file.content_type.startswith('image/') or 
            file.content_type == 'application/pdf'
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only image files and PDFs are supported"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Process with OCR service (handles both mock and real)
        if file.content_type == 'application/pdf':
            result = await ocr_service.process_pdf(file_content, file.filename or "document.pdf")
        else:
            result = await ocr_service.process_image(file_content, file.filename or "document.jpg")
        
        # Store user's event type choice with OCR result
        result.event_type = event_type
        result.source = "OCR"
        
        # Save OCR result to storage
        from ..services.storage import storage
        storage.save_ocr_result(result)
        
        return {
            "success": True,
            "data": {
                "document_id": result.document_id,
                "event_type": event_type,  # Echo back user's choice
                "extracted_data": {
                    "title": result.get_field_value("title"),
                    "day": result.get_field_value("day"),
                    "start_time": result.get_field_value("start_time"),
                    "end_time": result.get_field_value("end_time"),
                    "location": result.get_field_value("location")
                },
                "extracted_text": result.extracted_text,
                "confidence_score": result.confidence_score,
                "identified_fields": [field.dict() for field in result.identified_fields],
                "processing_timestamp": result.processing_timestamp.isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR processing failed: {str(e)}"
        )


@router.post("/confirm")
async def confirm_ocr_result(confirmation: OCRConfirmation):
    """
    Confirm OCR extracted data and create time block
    event_type was already specified during upload
    
    Body:
    {
        "document_id": "uuid",
        "confirmed_fields": {
            "title": "Math Class",
            "start_time": "2024-01-15T09:00:00",
            "end_time": "2024-01-15T10:30:00",
            "category": "education"
        }
    }
    """
    from ..services.storage import storage
    from ..services.scheduling_engine import scheduling_engine
    
    # Get OCR result with stored event_type
    ocr_result = storage.get_ocr_result(confirmation.document_id)
    if not ocr_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"OCR result with ID {confirmation.document_id} not found"
        )
    
    try:
        # Get event_type from stored OCR result
        event_type_str = ocr_result.event_type or "obligation"
        
        # Parse datetime fields
        start_time = confirmation.confirmed_fields.get("start_time")
        end_time = confirmation.confirmed_fields.get("end_time")
        
        if isinstance(start_time, str):
            start_time = datetime.fromisoformat(start_time)
        if isinstance(end_time, str):
            end_time = datetime.fromisoformat(end_time)
        
        # Create time block with user's pre-selected type
        timeblock = TimeBlock(
            title=confirmation.confirmed_fields.get("title", "Untitled Event"),
            start_time=start_time,
            end_time=end_time,
            event_type=EventType(event_type_str),
            source="OCR",
            category=confirmation.confirmed_fields.get("category", "imported"),
            tags=confirmation.confirmed_fields.get("tags", [])
        )
        
        # Save time block
        saved_block = storage.save_timeblock(timeblock)
        
        # Recalculate free time if it's an obligation
        if timeblock.event_type == EventType.OBLIGATION:
            scheduling_engine.calculate_free_time_slots(
                datetime.now(),
                datetime.now() + timedelta(days=30)
            )
        
        return {
            "success": True,
            "message": f"Event added as {event_type_str}",
            "timeblock": saved_block.to_dict()
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid data: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create time block: {str(e)}"
        )
