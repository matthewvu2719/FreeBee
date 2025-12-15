#!/usr/bin/env python3
"""
Simple test script to verify backend functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from app.models.timeblock import TimeBlockCreate
from app.models.event import Event
from app.services.timetable_manager import timetable_manager
from app.services.scheduling_engine import scheduling_engine
from app.services.storage import storage

def test_basic_functionality():
    """Test basic backend functionality"""
    print("🧪 Testing Gator Time Backend...")
    
    # Clear existing data
    storage.clear_all_data()
    print("✅ Storage cleared")
    
    # Test 1: Create a time block
    print("\n📅 Testing TimeBlock creation...")
    timeblock_data = TimeBlockCreate(
        title="Math Class",
        start_time=datetime.now().replace(hour=9, minute=0, second=0, microsecond=0),
        end_time=datetime.now().replace(hour=10, minute=30, second=0, microsecond=0),
        category="education"
    )
    
    created_block = timetable_manager.create_timeblock(timeblock_data)
    print(f"✅ Created time block: {created_block.title} ({created_block.duration_minutes()} minutes)")
    
    # Test 2: Get timetable display
    print("\n📊 Testing timetable display...")
    display = timetable_manager.get_timetable_display(datetime.now())
    print(f"✅ Timetable display generated with {display['summary']['total_blocks']} blocks")
    
    # Test 3: Calculate free time
    print("\n⏰ Testing free time calculation...")
    start_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    end_date = start_date + timedelta(days=1)
    
    free_slots = scheduling_engine.calculate_free_time_slots(start_date, end_date)
    total_free_hours = sum(slot.duration for slot in free_slots) / 60
    print(f"✅ Found {len(free_slots)} free time slots ({total_free_hours:.1f} hours)")
    
    # Test 4: Create and schedule an event
    print("\n🎯 Testing event scheduling...")
    event = Event(
        title="Study Session",
        duration=120,  # 2 hours
        priority="medium"
    )
    
    available_slots = scheduling_engine.find_best_time_slots(
        event, start_date, end_date, max_results=3
    )
    print(f"✅ Found {len(available_slots)} available slots for event")
    
    if available_slots:
        best_slot = available_slots[0]
        print(f"   Best slot: {best_slot.start_time.strftime('%H:%M')} - {best_slot.end_time.strftime('%H:%M')} (score: {best_slot.score:.2f})")
    
    # Test 5: Test conflict detection
    print("\n⚠️  Testing conflict detection...")
    if available_slots:
        conflicts = scheduling_engine.detect_conflicts(available_slots[0])
        print(f"✅ Conflict detection: {len(conflicts)} conflicts found")
    
    print("\n🎉 All tests completed successfully!")
    print(f"📈 Backend Summary:")
    print(f"   - Time blocks: {len(storage.get_all_timeblocks())}")
    print(f"   - Events: {len(storage.get_all_events())}")
    print(f"   - Free time slots: {len(storage.get_freetime_slots())}")

if __name__ == "__main__":
    try:
        test_basic_functionality()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)