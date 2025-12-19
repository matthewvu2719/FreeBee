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
        
        # Include structured timetable data if available
        response_data = {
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
        
        # Add structured timetable data if available
        if hasattr(result, 'structured_data') and result.structured_data:
            response_data["structured_data"] = result.structured_data
        
        return {
            "success": True,
            "data": response_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR processing failed: {str(e)}"
        )


@router.post("/confirm-timetable")
async def confirm_timetable_result(confirmation: OCRConfirmation):
    """
    Confirm structured timetable data and create multiple time blocks
    Processes the full geometric reconstruction results
    """
    from ..services.storage import storage
    from ..services.scheduling_engine import scheduling_engine
    
    # Get OCR result with structured timetable
    ocr_result = storage.get_ocr_result(confirmation.document_id)
    if not ocr_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"OCR result with ID {confirmation.document_id} not found"
        )
    
    try:
        # Get event_type from stored OCR result
        event_type_str = ocr_result.event_type or "obligation"
        event_type = EventType(event_type_str)
        
        created_blocks = []
        
        # Process structured timetable data if available
        if hasattr(ocr_result, 'structured_data') and ocr_result.structured_data:
            print(f"🔄 Processing structured timetable with {len(ocr_result.structured_data)} days")
            
            for day, events in ocr_result.structured_data.items():
                print(f"📅 Processing {day}: {len(events)} events")
                
                for event in events:
                    # Parse time strings to datetime
                    start_time_str = event.get('start_time', '9:00')
                    end_time_str = event.get('end_time', '10:00')
                    
                    # Convert day name to next occurrence
                    start_datetime = _parse_timetable_datetime(start_time_str, day)
                    end_datetime = _parse_timetable_datetime(end_time_str, day)
                    
                    # Create time block for each course
                    course_title = event.get('course_name') or event.get('course_code') or 'Course'
                    location = event.get('location', '')
                    if location:
                        course_title += f" [{location}]"
                    
                    timeblock = TimeBlock(
                        title=course_title,
                        start_time=start_datetime,
                        end_time=end_datetime,
                        event_type=event_type,
                        source="OCR_Timetable",
                        category="course",
                        tags=[day.lower(), "timetable"]
                    )
                    
                    # Save time block
                    saved_block = storage.save_timeblock(timeblock)
                    created_blocks.append(saved_block)
                    print(f"✅ Created: {course_title} on {day} {start_time_str}-{end_time_str}")
        
        # Recalculate free time if obligations were added
        if event_type == EventType.OBLIGATION and created_blocks:
            now = datetime.now().replace(tzinfo=None)
            scheduling_engine.calculate_free_time_slots(
                now,
                now + timedelta(days=30)
            )
        
        return {
            "success": True,
            "message": f"Created {len(created_blocks)} time blocks from timetable",
            "timeblocks": [block.to_dict() for block in created_blocks],
            "event_type": event_type_str
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process timetable: {str(e)}"
        )

def _parse_timetable_datetime(time_str: str, day_name: str) -> datetime:
    """Convert time string and day name to next occurrence datetime"""
    # Get next occurrence of the day
    days_of_week = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    today = datetime.now().date()
    today_weekday = today.weekday()
    
    target_weekday = days_of_week.index(day_name.lower())
    days_ahead = target_weekday - today_weekday
    if days_ahead <= 0:  # Target day already happened this week
        days_ahead += 7
    
    target_date = today + timedelta(days=days_ahead)
    
    # Parse time (handle formats like "8:00", "14:30")
    try:
        if ':' in time_str:
            hour, minute = map(int, time_str.split(':'))
        else:
            hour = int(time_str)
            minute = 0
    except:
        hour, minute = 9, 0  # Default fallback
    
    return datetime.combine(target_date, datetime.min.time().replace(hour=hour, minute=minute))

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
        
        # Create time block with user's pre-selected type (with validation)
        title = confirmation.confirmed_fields.get("title") or "Untitled Event"
        title = str(title).strip() or "Untitled Event"  # Force string
        
        # Ensure end_time > start_time
        if end_time <= start_time:
            end_time = start_time.replace(hour=start_time.hour + 1)
        
        timeblock = TimeBlock(
            title=title,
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
            now = datetime.now().replace(tzinfo=None)  # Ensure naive datetime
            scheduling_engine.calculate_free_time_slots(
                now,
                now + timedelta(days=30)
            )
        
        return {
            "success": True,
            "message": f"Event added as {event_type_str}",
            "timeblock": saved_block.to_dict()
        }
        
    except ValueError as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid data: {str(e)}"
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create time block: {str(e)}"
        )
