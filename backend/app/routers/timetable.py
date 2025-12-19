"""
Timetable Router for schedule management
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime, timedelta

from ..models.timeblock import TimeBlock, TimeBlockCreate, TimeBlockUpdate
from ..models.freetime import FreeTimeSlot
from ..services.storage import storage
from ..services.timetable_manager import timetable_manager

router = APIRouter(prefix="/timetable", tags=["timetable"])

@router.get("/blocks", response_model=List[TimeBlock])
async def get_all_timeblocks():
    """Get all time blocks in the timetable"""
    try:
        return storage.get_all_timeblocks()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve time blocks: {str(e)}"
        )

@router.get("/blocks/{block_id}", response_model=TimeBlock)
async def get_timeblock(block_id: str):
    """Get a specific time block by ID"""
    timeblock = storage.get_timeblock(block_id)
    if not timeblock:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Time block with ID {block_id} not found"
        )
    return timeblock

@router.post("/blocks", response_model=TimeBlock, status_code=status.HTTP_201_CREATED)
async def create_timeblock(timeblock_data: TimeBlockCreate):
    """Create a new time block"""
    try:
        # Use TimetableManager for creation with validation and recurrence
        saved_block = timetable_manager.create_timeblock(timeblock_data)
        return saved_block
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create time block: {str(e)}"
        )

@router.put("/blocks/{block_id}", response_model=TimeBlock)
async def update_timeblock(block_id: str, update_data: TimeBlockUpdate):
    """Update an existing time block"""
    # Get existing time block
    existing_block = storage.get_timeblock(block_id)
    if not existing_block:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Time block with ID {block_id} not found"
        )
    
    try:
        # Update fields
        update_dict = update_data.dict(exclude_unset=True)
        updated_data = existing_block.dict()
        updated_data.update(update_dict)
        
        # Create updated time block
        updated_block = TimeBlock(**updated_data)
        
        # Check for overlaps with other blocks
        all_blocks = storage.get_all_timeblocks()
        for other_block in all_blocks:
            if other_block.id != block_id and updated_block.overlaps_with(other_block):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Updated time block would overlap with: {other_block.title}"
                )
        
        # Save updated block
        saved_block = storage.save_timeblock(updated_block)
        return saved_block
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update time block: {str(e)}"
        )

@router.delete("/blocks/{block_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_timeblock(block_id: str):
    """Delete a time block"""
    success = storage.delete_timeblock(block_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Time block with ID {block_id} not found"
        )

@router.get("/free-time", response_model=List[FreeTimeSlot])
async def get_free_time_slots(start_date: str = None, end_date: str = None, min_duration: int = 30):
    """Get available free time slots for a date range"""
    try:
        from ..services.scheduling_engine import scheduling_engine
        
        # Default to current week if no dates provided
        if not start_date:
            start = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        else:
            start = datetime.fromisoformat(start_date)
            
        if not end_date:
            end = start + timedelta(days=7)
        else:
            end = datetime.fromisoformat(end_date)
        
        # Calculate free time slots
        free_slots = scheduling_engine.calculate_free_time_slots(start, end, min_duration)
        return free_slots
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {str(e)}"
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate free time slots: {str(e)}"
        )

@router.get("/free-time/summary", response_model=dict)
async def get_free_time_summary(start_date: str = None, days: int = 7):
    """Get summary of free time for multiple days"""
    try:
        from ..services.scheduling_engine import scheduling_engine
        
        if not start_date:
            start = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        else:
            start = datetime.fromisoformat(start_date)
        
        daily_summaries = []
        total_free_hours = 0
        
        for i in range(days):
            current_date = start + timedelta(days=i)
            daily_summary = scheduling_engine.get_daily_schedule_summary(current_date)
            daily_summaries.append(daily_summary)
            total_free_hours += daily_summary["free_hours"]
        
        return {
            "period_start": start.date().isoformat(),
            "period_days": days,
            "total_free_hours": round(total_free_hours, 2),
            "average_free_hours_per_day": round(total_free_hours / days, 2),
            "daily_summaries": daily_summaries
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get free time summary: {str(e)}"
        )

@router.get("/", response_model=dict)
async def get_timetable_summary():
    """Get a summary of the current timetable"""
    try:
        # Use current date for weekly view
        current_date = datetime.now()
        return timetable_manager.get_timetable_display(current_date)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get timetable summary: {str(e)}"
        )

@router.get("/weekly", response_model=dict)
async def get_weekly_timetable(start_date: str = None):
    """Get weekly timetable view"""
    try:
        if start_date:
            date = datetime.fromisoformat(start_date)
        else:
            date = datetime.now()
        
        return timetable_manager.get_timetable_display(date)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get weekly timetable: {str(e)}"
        )


@router.get("/free-time-schedule", response_model=dict)
async def get_free_time_schedule(start_date: str = None, end_date: str = None):
    """
    Get FREE-TIME-FIRST schedule showing only free time with allocated activities
    This is what the UI displays - obligations are hidden
    
    Returns free time slots with status:
    - "unused_free": Available for new activities
    - "allocated_free": Has free_activity scheduled
    """
    from ..services.scheduling_engine import scheduling_engine
    from ..models.base import EventType
    
    try:
        # Default to current week if no dates provided
        if not start_date:
            start = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        else:
            start = datetime.fromisoformat(start_date)
            
        if not end_date:
            end = start + timedelta(days=7)
        else:
            end = datetime.fromisoformat(end_date)
        
        # Calculate free time (gaps between obligations)
        free_slots = scheduling_engine.calculate_free_time_slots(start, end, min_duration=30)
        
        # Get free activities (user's leisure activities to display)
        all_blocks = storage.get_all_timeblocks()
        free_activities = [
            block for block in all_blocks
            if block.event_type == EventType.FREE_ACTIVITY
            and start <= block.start_time < end
        ]
        
        # Build FREE-TIME-FIRST schedule
        schedule = []
        total_free_minutes = 0
        total_allocated_minutes = 0
        
        for slot in free_slots:
            # Find free activities in this slot
            activities_in_slot = []
            allocated_minutes = 0
            
            for activity in free_activities:
                if (slot.start_time <= activity.start_time < slot.end_time or
                    slot.start_time < activity.end_time <= slot.end_time):
                    activities_in_slot.append({
                        "id": activity.id,
                        "title": activity.title,
                        "start": activity.start_time.strftime("%H:%M"),
                        "end": activity.end_time.strftime("%H:%M"),
                        "duration_minutes": activity.duration_minutes(),
                        "category": activity.category,
                        "tags": activity.tags
                    })
                    allocated_minutes += activity.duration_minutes()
            
            remaining_minutes = slot.duration - allocated_minutes
            status = "allocated_free" if activities_in_slot else "unused_free"
            
            schedule.append({
                "date": slot.start_time.date().isoformat(),
                "start": slot.start_time.strftime("%H:%M"),
                "end": slot.end_time.strftime("%H:%M"),
                "duration_minutes": slot.duration,
                "status": status,
                "activities": activities_in_slot,
                "remaining_minutes": max(0, remaining_minutes),
                "day_of_week": slot.day_of_week
            })
            
            total_free_minutes += slot.duration
            total_allocated_minutes += allocated_minutes
        
        return {
            "period_start": start.date().isoformat(),
            "period_end": end.date().isoformat(),
            "total_free_hours": round(total_free_minutes / 60, 2),
            "total_allocated_hours": round(total_allocated_minutes / 60, 2),
            "total_unused_hours": round((total_free_minutes - total_allocated_minutes) / 60, 2),
            "schedule": schedule,
            "summary": {
                "total_free_slots": len(schedule),
                "unused_slots": len([s for s in schedule if s["status"] == "unused_free"]),
                "allocated_slots": len([s for s in schedule if s["status"] == "allocated_free"]),
                "total_activities": len(free_activities)
            }
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate free-time schedule: {str(e)}"
        )
