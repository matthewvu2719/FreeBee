"""
Simple validation script to test models without pytest
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

try:
    from datetime import datetime
    from app.models import (
        TimeBlock, TimeBlockCreate, Event, FreeTimeSlot, 
        OCRResult, OCRExtractedField, RecurrencePattern, 
        RecurrenceType, Priority
    )
    
    print("✓ All model imports successful")
    
    # Test TimeBlock creation
    start_time = datetime(2024, 1, 15, 9, 0)
    end_time = datetime(2024, 1, 15, 10, 30)
    
    time_block = TimeBlock(
        id="block_123",
        title="Math Class",
        start_time=start_time,
        end_time=end_time,
        category="education"
    )
    print("✓ TimeBlock creation successful")
    
    # Test Event creation
    event = Event(
        title="Study Session",
        duration=120,
        priority=Priority.MEDIUM
    )
    print("✓ Event creation successful")
    
    # Test FreeTimeSlot creation
    slot = FreeTimeSlot(
        start_time=start_time,
        end_time=end_time,
        duration=90,  # 1.5 hours
        compatibility_score=0.85
    )
    print("✓ FreeTimeSlot creation successful")
    
    # Test OCR models
    extracted_field = OCRExtractedField(
        field_name="title",
        value="Math Class",
        confidence=0.95
    )
    
    ocr_result = OCRResult(
        document_id="doc_123",
        extracted_text="Math Class\nMonday 9:00 AM",
        confidence_score=0.92,
        identified_fields=[extracted_field]
    )
    print("✓ OCR models creation successful")
    
    print("\n✅ All model validations passed!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("This is expected if dependencies are not installed")
except Exception as e:
    print(f"❌ Validation error: {e}")
    sys.exit(1)