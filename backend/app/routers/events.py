"""
Events Router for event scheduling and management
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime, timedelta

from ..models.event import Event, SchedulingRequest, SchedulingResponse, TimeSlot, Conflict
from ..models.timeblock import TimeBlock
from ..models.freetime import FreeTimeSlot
from ..services.storage import storage
from ..services.scheduling_engine import scheduling_engine

router = APIRouter(prefix="/events", tags=["events"])

@router.get("/", response_model=List[Event])
async def get_all_events():
    """Get all events"""
    try:
        return storage.get_all_events()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve events: {str(e)}"
        )

@router.get("/{event_id}", response_model=Event)
async def get_event(event_id: str):
    """Get a specific event by ID"""
    event = storage.get_event(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found"
        )
    return event

@router.post("/", response_model=Event, status_code=status.HTTP_201_CREATED)
async def create_event(event: Event):
    """Create a new event"""
    try:
        saved_event = storage.save_event(event)
        return saved_event
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create event: {str(e)}"
        )

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: str):
    """Delete an event"""
    success = storage.delete_event(event_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found"
        )

@router.post("/schedule", response_model=SchedulingResponse)
async def schedule_event(request: SchedulingRequest):
    """Schedule an event and find the best time slots"""
    try:
        event = request.event
        
        # Define search range (next 7 days)
        start_date = datetime.now()
        end_date = start_date + timedelta(days=7)
        
        # Find best time slots using scheduling engine
        available_slots = scheduling_engine.find_best_time_slots(
            event, start_date, end_date, max_results=5
        )
        
        if not available_slots:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No available time slots found for this event"
            )
        
        # Get primary slot and conflicts
        primary_slot = available_slots[0]
        conflicts = scheduling_engine.detect_conflicts(primary_slot)
        
        # Get backup slots
        backup_slots = available_slots[1:4]
        
        return SchedulingResponse(
            primary_slot=primary_slot,
            backup_slots=backup_slots,
            conflicts=conflicts
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to schedule event: {str(e)}"
        )

@router.post("/schedule/{event_id}/accept", response_model=TimeBlock)
async def accept_scheduled_event(event_id: str, time_slot: TimeSlot):
    """Accept a scheduled event and add it to the timetable"""
    # Get the event
    event = storage.get_event(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with ID {event_id} not found"
        )
    
    try:
        # Create a time block from the event and time slot
        timeblock = TimeBlock(
            title=event.title,
            start_time=time_slot.start_time,
            end_time=time_slot.end_time,
            category="event",
            recurrence=None
        )
        
        # Check for conflicts
        existing_blocks = storage.get_all_timeblocks()
        for existing in existing_blocks:
            if timeblock.overlaps_with(existing):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Time slot conflicts with existing block: {existing.title}"
                )
        
        # Save the time block
        saved_block = storage.save_timeblock(timeblock)
        
        # Remove the event from pending events
        storage.delete_event(event_id)
        
        return saved_block
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to accept scheduled event: {str(e)}"
        )

@router.get("/daily-schedule/{date}", response_model=dict)
async def get_daily_schedule(date: str):
    """Get daily schedule summary for a specific date"""
    try:
        target_date = datetime.fromisoformat(date)
        return scheduling_engine.get_daily_schedule_summary(target_date)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get daily schedule: {str(e)}"
        )