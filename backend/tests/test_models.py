"""
Tests for Pydantic models
"""
import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError
from hypothesis import given, strategies as st
from app.models import (
    TimeBlock, TimeBlockCreate, TimeBlockUpdate,
    Event, TimeSlot, SchedulingRequest, SchedulingResponse,
    FreeTimeSlot, OCRResult, OCRExtractedField,
    RecurrencePattern, RecurrenceType, Priority
)

class TestTimeBlock:
    def test_valid_time_block_creation(self):
        """Test creating a valid time block"""
        start_time = datetime(2024, 1, 15, 9, 0)
        end_time = datetime(2024, 1, 15, 10, 30)
        
        time_block = TimeBlock(
            id="block_123",
            title="Math Class",
            start_time=start_time,
            end_time=end_time,
            category="education"
        )
        
        assert time_block.id == "block_123"
        assert time_block.title == "Math Class"
        assert time_block.start_time == start_time
        assert time_block.end_time == end_time
        assert time_block.category == "education"
        assert time_block.recurrence is None

    def test_time_block_with_recurrence(self):
        """Test time block with recurrence pattern"""
        start_time = datetime(2024, 1, 15, 9, 0)
        end_time = datetime(2024, 1, 15, 10, 30)
        recurrence = RecurrencePattern(
            type=RecurrenceType.WEEKLY,
            interval=1,
            end_date=datetime(2024, 5, 15, 10, 30)
        )
        
        time_block = TimeBlock(
            id="block_123",
            title="Math Class",
            start_time=start_time,
            end_time=end_time,
            recurrence=recurrence,
            category="education"
        )
        
        assert time_block.recurrence.type == RecurrenceType.WEEKLY
        assert time_block.recurrence.interval == 1

    def test_invalid_time_block_end_before_start(self):
        """Test that end time before start time raises validation error"""
        start_time = datetime(2024, 1, 15, 10, 30)
        end_time = datetime(2024, 1, 15, 9, 0)  # Before start time
        
        with pytest.raises(ValidationError) as exc_info:
            TimeBlock(
                id="block_123",
                title="Math Class",
                start_time=start_time,
                end_time=end_time,
                category="education"
            )
        
        assert "End time must be after start time" in str(exc_info.value)

    def test_empty_title_validation(self):
        """Test that empty title raises validation error"""
        start_time = datetime(2024, 1, 15, 9, 0)
        end_time = datetime(2024, 1, 15, 10, 30)
        
        with pytest.raises(ValidationError):
            TimeBlock(
                id="block_123",
                title="",  # Empty title
                start_time=start_time,
                end_time=end_time,
                category="education"
            )

class TestEvent:
    def test_valid_event_creation(self):
        """Test creating a valid event"""
        event = Event(
            id="event_123",
            title="Study Session",
            duration=120,
            priority=Priority.MEDIUM
        )
        
        assert event.id == "event_123"
        assert event.title == "Study Session"
        assert event.duration == 120
        assert event.priority == Priority.MEDIUM

    def test_invalid_duration(self):
        """Test that negative duration raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            Event(
                title="Study Session",
                duration=-30,  # Negative duration
                priority=Priority.MEDIUM
            )
        
        assert "Input should be greater than 0" in str(exc_info.value)

class TestFreeTimeSlot:
    def test_valid_free_time_slot(self):
        """Test creating a valid free time slot"""
        start_time = datetime(2024, 1, 15, 14, 0)
        end_time = datetime(2024, 1, 15, 16, 0)
        duration = 120  # 2 hours
        
        slot = FreeTimeSlot(
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            compatibility_score=0.85
        )
        
        assert slot.start_time == start_time
        assert slot.end_time == end_time
        assert slot.duration == duration
        assert slot.compatibility_score == 0.85

    def test_duration_mismatch_validation(self):
        """Test that duration must match time range"""
        start_time = datetime(2024, 1, 15, 14, 0)
        end_time = datetime(2024, 1, 15, 16, 0)  # 2 hours = 120 minutes
        duration = 60  # 1 hour - doesn't match
        
        with pytest.raises(ValidationError) as exc_info:
            FreeTimeSlot(
                start_time=start_time,
                end_time=end_time,
                duration=duration,
                compatibility_score=0.85
            )
        
        assert "Duration must match the time range" in str(exc_info.value)

class TestOCRResult:
    def test_valid_ocr_result(self):
        """Test creating a valid OCR result"""
        extracted_field = OCRExtractedField(
            field_name="title",
            value="Math Class",
            confidence=0.95,
            bounding_box=[10, 20, 100, 30]
        )
        
        ocr_result = OCRResult(
            document_id="doc_123",
            extracted_text="Math Class\nMonday 9:00 AM",
            confidence_score=0.92,
            identified_fields=[extracted_field]
        )
        
        assert ocr_result.document_id == "doc_123"
        assert ocr_result.confidence_score == 0.92
        assert len(ocr_result.identified_fields) == 1
        assert ocr_result.identified_fields[0].field_name == "title"

    def test_invalid_confidence_score(self):
        """Test that confidence score must be between 0 and 1"""
        with pytest.raises(ValidationError):
            OCRResult(
                document_id="doc_123",
                extracted_text="Test text",
                confidence_score=1.5,  # Invalid confidence score
                identified_fields=[]
            )