"""
SchedulingEngine for calculating free time and scheduling events
"""
from datetime import datetime, timedelta, time
from typing import List, Optional, Tuple
from ..models.timeblock import TimeBlock
from ..models.freetime import FreeTimeSlot
from ..models.event import Event, TimeSlot, Conflict
from ..services.storage import storage

class SchedulingEngine:
    """Engine for calculating free time slots and scheduling events"""
    
    def __init__(self, min_slot_duration: int = 30):
        """
        Initialize scheduling engine
        
        Args:
            min_slot_duration: Minimum duration for free time slots in minutes
        """
        self.min_slot_duration = min_slot_duration
        self.storage = storage
        
        # Default working hours
        self.work_start_hour = 8  # 8 AM
        self.work_end_hour = 20   # 8 PM

    def calculate_free_time_slots(self, 
                                start_date: datetime, 
                                end_date: datetime,
                                min_duration: Optional[int] = None) -> List[FreeTimeSlot]:
        """
        Calculate all free time slots within a date range
        
        Args:
            start_date: Start of the date range
            end_date: End of the date range
            min_duration: Minimum duration for slots (defaults to min_slot_duration)
            
        Returns:
            List of available free time slots
        """
        if min_duration is None:
            min_duration = self.min_slot_duration
            
        # Get all time blocks in the range
        timeblocks = self._get_timeblocks_in_range(start_date, end_date)
        
        # Generate free time slots
        free_slots = []
        current_date = start_date.date()
        end_date_only = end_date.date()
        
        while current_date <= end_date_only:
            daily_slots = self._calculate_daily_free_slots(current_date, timeblocks, min_duration)
            free_slots.extend(daily_slots)
            current_date += timedelta(days=1)
        
        # Update storage with calculated slots
        self.storage.save_freetime_slots(free_slots)
        
        return free_slots

    def find_best_time_slots(self, 
                           event: Event, 
                           start_date: datetime,
                           end_date: datetime,
                           max_results: int = 5) -> List[TimeSlot]:
        """
        Find the best time slots for scheduling an event
        
        Args:
            event: Event to schedule
            start_date: Start of search range
            end_date: End of search range
            max_results: Maximum number of results to return
            
        Returns:
            List of best time slots sorted by compatibility score
        """
        # Calculate free time slots
        free_slots = self.calculate_free_time_slots(start_date, end_date, event.duration)
        
        # Convert to time slots with scoring
        time_slots = []
        for slot in free_slots:
            if slot.can_fit_event(event.duration):
                # Calculate end time for the event
                event_end = slot.start_time + timedelta(minutes=event.duration)
                
                # Ensure event fits within the free slot
                if event_end <= slot.end_time:
                    score = self._calculate_event_compatibility_score(slot, event)
                    
                    time_slots.append(TimeSlot(
                        start_time=slot.start_time,
                        end_time=event_end,
                        score=score
                    ))
        
        # Sort by score (highest first) and return top results
        time_slots.sort(key=lambda x: x.score, reverse=True)
        return time_slots[:max_results]

    def detect_conflicts(self, proposed_slot: TimeSlot) -> List[Conflict]:
        """
        Detect conflicts with existing time blocks
        
        Args:
            proposed_slot: Proposed time slot for an event
            
        Returns:
            List of conflicts found
        """
        conflicts = []
        timeblocks = self.storage.get_all_timeblocks()
        
        for block in timeblocks:
            if self._time_ranges_overlap(
                proposed_slot.start_time, proposed_slot.end_time,
                block.start_time, block.end_time
            ):
                overlap_start = max(proposed_slot.start_time, block.start_time)
                overlap_end = min(proposed_slot.end_time, block.end_time)
                
                conflicts.append(Conflict(
                    conflicting_block_id=block.id,
                    conflicting_block_title=block.title,
                    overlap_start=overlap_start,
                    overlap_end=overlap_end
                ))
        
        return conflicts

    def get_daily_schedule_summary(self, date: datetime) -> dict:
        """Get summary of schedule for a specific day"""
        start_of_day = datetime.combine(date.date(), time(self.work_start_hour))
        end_of_day = datetime.combine(date.date(), time(self.work_end_hour))
        
        # Get time blocks for the day
        timeblocks = self._get_timeblocks_in_range(start_of_day, end_of_day)
        day_blocks = [block for block in timeblocks if block.start_time.date() == date.date()]
        
        # Calculate free time
        free_slots = self._calculate_daily_free_slots(date.date(), timeblocks, self.min_slot_duration)
        
        # Calculate statistics
        total_scheduled = sum(block.duration_minutes() for block in day_blocks)
        total_free = sum(slot.duration for slot in free_slots)
        total_work_minutes = (self.work_end_hour - self.work_start_hour) * 60
        
        return {
            "date": date.date().isoformat(),
            "scheduled_blocks": len(day_blocks),
            "scheduled_hours": round(total_scheduled / 60, 2),
            "free_slots": len(free_slots),
            "free_hours": round(total_free / 60, 2),
            "utilization_percentage": round((total_scheduled / total_work_minutes) * 100, 1),
            "blocks": [block.dict() for block in day_blocks],
            "free_time_slots": [slot.dict() for slot in free_slots]
        }

    def _get_timeblocks_in_range(self, start_date: datetime, end_date: datetime) -> List[TimeBlock]:
        """Get all time blocks that overlap with the given date range"""
        all_blocks = self.storage.get_all_timeblocks()
        
        return [
            block for block in all_blocks
            if self._time_ranges_overlap(
                start_date, end_date,
                block.start_time, block.end_time
            )
        ]
    
    def _get_obligations_in_range(self, start_date: datetime, end_date: datetime) -> List[TimeBlock]:
        """
        Get only OBLIGATIONS in the date range
        FREE-TIME-FIRST: Only obligations remove free time
        """
        from ..models.base import EventType
        all_blocks = self.storage.get_all_timeblocks()
        
        return [
            block for block in all_blocks
            if block.event_type == EventType.OBLIGATION
            and self._time_ranges_overlap(
                start_date, end_date,
                block.start_time, block.end_time
            )
        ]
    
    def _get_free_activities_in_range(self, start_date: datetime, end_date: datetime) -> List[TimeBlock]:
        """
        Get only FREE_ACTIVITIES in the date range
        FREE-TIME-FIRST: Free activities consume free time but are displayed
        """
        from ..models.base import EventType
        all_blocks = self.storage.get_all_timeblocks()
        
        return [
            block for block in all_blocks
            if block.event_type == EventType.FREE_ACTIVITY
            and self._time_ranges_overlap(
                start_date, end_date,
                block.start_time, block.end_time
            )
        ]

    def _calculate_daily_free_slots(self, 
                                  date, 
                                  timeblocks: List[TimeBlock], 
                                  min_duration: int) -> List[FreeTimeSlot]:
        """
        Calculate free time slots for a single day
        FREE-TIME-FIRST: Only obligations remove free time
        """
        from ..models.base import EventType
        
        # Define work day boundaries
        day_start = datetime.combine(date, time(self.work_start_hour))
        day_end = datetime.combine(date, time(self.work_end_hour))
        
        # Get ONLY obligations for this day (free activities don't remove free time)
        day_blocks = [
            block for block in timeblocks 
            if block.start_time.date() == date
            and block.event_type == EventType.OBLIGATION
        ]
        day_blocks.sort(key=lambda x: x.start_time)
        
        free_slots = []
        current_time = day_start
        
        for block in day_blocks:
            # Check if there's free time before this block
            if current_time < block.start_time:
                gap_duration = int((block.start_time - current_time).total_seconds() / 60)
                
                if gap_duration >= min_duration:
                    free_slots.append(FreeTimeSlot(
                        start_time=current_time,
                        end_time=block.start_time,
                        duration=gap_duration,
                        compatibility_score=self._calculate_slot_base_score(current_time)
                    ))
            
            # Move current time to end of this block
            current_time = max(current_time, block.end_time)
        
        # Check for free time after the last block
        if current_time < day_end:
            gap_duration = int((day_end - current_time).total_seconds() / 60)
            
            if gap_duration >= min_duration:
                free_slots.append(FreeTimeSlot(
                    start_time=current_time,
                    end_time=day_end,
                    duration=gap_duration,
                    compatibility_score=self._calculate_slot_base_score(current_time)
                ))
        
        return free_slots

    def _calculate_event_compatibility_score(self, slot: FreeTimeSlot, event: Event) -> float:
        """Calculate how well an event fits in a time slot"""
        base_score = slot.compatibility_score
        
        # Priority-based scoring
        priority_bonus = {
            "high": 0.2,
            "medium": 0.1,
            "low": 0.0
        }
        score = base_score + priority_bonus.get(event.priority.value, 0.0)
        
        # Time of day preferences
        hour = slot.start_time.hour
        
        # Morning preference for high priority
        if event.priority.value == "high" and 9 <= hour <= 11:
            score += 0.15
        
        # Afternoon preference for medium priority
        elif event.priority.value == "medium" and 14 <= hour <= 16:
            score += 0.1
        
        # Duration fit bonus (prefer slots that closely match event duration)
        duration_ratio = event.duration / slot.duration
        if 0.5 <= duration_ratio <= 0.8:  # Event uses 50-80% of slot
            score += 0.1
        
        # Weekday preference for work-related events
        if slot.start_time.weekday() < 5:  # Monday to Friday
            score += 0.05
        
        return min(score, 1.0)  # Cap at 1.0

    def _calculate_slot_base_score(self, start_time: datetime) -> float:
        """Calculate base compatibility score for a time slot"""
        hour = start_time.hour
        weekday = start_time.weekday()
        
        # Base score
        score = 0.5
        
        # Time of day scoring
        if 9 <= hour <= 11:  # Morning prime time
            score += 0.2
        elif 14 <= hour <= 16:  # Afternoon prime time
            score += 0.15
        elif 8 <= hour <= 9 or 16 <= hour <= 18:  # Good times
            score += 0.1
        
        # Weekday bonus
        if weekday < 5:  # Monday to Friday
            score += 0.1
        
        return min(score, 1.0)

    def _time_ranges_overlap(self, start1: datetime, end1: datetime, 
                           start2: datetime, end2: datetime) -> bool:
        """Check if two time ranges overlap"""
        return start1 < end2 and end1 > start2

# Global scheduling engine instance
scheduling_engine = SchedulingEngine()