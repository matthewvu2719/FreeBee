"""
TimetableManager for managing timetable operations and recurrence patterns
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from ..models.timeblock import TimeBlock, TimeBlockCreate
from ..models.base import RecurrencePattern, RecurrenceType
from ..services.storage import storage

class TimetableManager:
    """Manages timetable operations with validation and recurrence pattern support"""
    
    def __init__(self):
        self.storage = storage

    def create_timeblock(self, timeblock_data: TimeBlockCreate) -> TimeBlock:
        """Create a new time block with validation"""
        # Convert to TimeBlock
        timeblock = timeblock_data.to_timeblock()
        
        # Validate against existing blocks
        self._validate_no_conflicts(timeblock)
        
        # Save the time block
        saved_block = self.storage.save_timeblock(timeblock)
        
        # Apply recurrence pattern if specified
        if timeblock.recurrence:
            self._apply_recurrence_pattern(saved_block)
        
        return saved_block

    def update_timeblock(self, timeblock_id: str, updates: Dict[str, Any]) -> TimeBlock:
        """Update an existing time block"""
        existing_block = self.storage.get_timeblock(timeblock_id)
        if not existing_block:
            raise ValueError(f"Time block with ID {timeblock_id} not found")
        
        # Apply updates
        updated_data = existing_block.dict()
        updated_data.update(updates)
        updated_block = TimeBlock(**updated_data)
        
        # Validate against other blocks
        self._validate_no_conflicts(updated_block, exclude_id=timeblock_id)
        
        # Save updated block
        return self.storage.save_timeblock(updated_block)

    def delete_timeblock(self, timeblock_id: str, delete_recurrence: bool = False) -> bool:
        """Delete a time block and optionally its recurrence instances"""
        if delete_recurrence:
            # Find and delete all related recurrence instances
            self._delete_recurrence_instances(timeblock_id)
        
        return self.storage.delete_timeblock(timeblock_id)

    def get_weekly_timetable(self, start_date: datetime) -> Dict[str, List[TimeBlock]]:
        """Get timetable organized by days of the week"""
        # Calculate week boundaries
        week_start = start_date - timedelta(days=start_date.weekday())
        week_end = week_start + timedelta(days=7)
        
        # Get all time blocks
        all_blocks = self.storage.get_all_timeblocks()
        
        # Filter blocks within the week
        week_blocks = [
            block for block in all_blocks
            if week_start <= block.start_time < week_end
        ]
        
        # Organize by day
        weekly_schedule = {
            'monday': [],
            'tuesday': [],
            'wednesday': [],
            'thursday': [],
            'friday': [],
            'saturday': [],
            'sunday': []
        }
        
        day_names = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        for block in week_blocks:
            day_name = day_names[block.start_time.weekday()]
            weekly_schedule[day_name].append(block)
        
        # Sort blocks within each day by start time
        for day_blocks in weekly_schedule.values():
            day_blocks.sort(key=lambda x: x.start_time)
        
        return weekly_schedule

    def get_timetable_display(self, start_date: datetime) -> Dict[str, Any]:
        """Get formatted timetable display with time grid"""
        weekly_schedule = self.get_weekly_timetable(start_date)
        
        # Create time grid (8 AM to 8 PM in 30-minute slots)
        time_slots = []
        current_time = datetime.combine(start_date.date(), datetime.min.time().replace(hour=8))
        end_time = current_time.replace(hour=20)
        
        while current_time < end_time:
            time_slots.append(current_time.strftime("%H:%M"))
            current_time += timedelta(minutes=30)
        
        return {
            "week_start": start_date.strftime("%Y-%m-%d"),
            "time_slots": time_slots,
            "schedule": weekly_schedule,
            "summary": self._get_week_summary(weekly_schedule)
        }

    def _validate_no_conflicts(self, timeblock: TimeBlock, exclude_id: Optional[str] = None):
        """Validate that a time block doesn't conflict with existing ones"""
        existing_blocks = self.storage.get_all_timeblocks()
        
        for existing in existing_blocks:
            if exclude_id and existing.id == exclude_id:
                continue
                
            if timeblock.overlaps_with(existing):
                raise ValueError(
                    f"Time block '{timeblock.title}' conflicts with existing block '{existing.title}' "
                    f"({existing.start_time.strftime('%Y-%m-%d %H:%M')} - {existing.end_time.strftime('%H:%M')})"
                )

    def _apply_recurrence_pattern(self, base_block: TimeBlock):
        """Apply recurrence pattern to create recurring time blocks"""
        if not base_block.recurrence:
            return
        
        pattern = base_block.recurrence
        current_date = base_block.start_time
        
        # Calculate end date for recurrence
        if pattern.end_date:
            end_date = pattern.end_date
        else:
            # Default to 3 months if no end date specified
            end_date = current_date + timedelta(days=90)
        
        # Generate recurring instances
        instances_created = 0
        max_instances = 100  # Safety limit
        
        while current_date < end_date and instances_created < max_instances:
            # Calculate next occurrence
            if pattern.type == RecurrenceType.DAILY:
                next_date = current_date + timedelta(days=pattern.interval)
            elif pattern.type == RecurrenceType.WEEKLY:
                next_date = current_date + timedelta(weeks=pattern.interval)
            elif pattern.type == RecurrenceType.MONTHLY:
                # Approximate monthly recurrence
                next_date = current_date + timedelta(days=30 * pattern.interval)
            else:
                break
            
            if next_date >= end_date:
                break
            
            # Create recurring instance
            duration = base_block.end_time - base_block.start_time
            recurring_block = TimeBlock(
                title=f"{base_block.title} (Recurring)",
                start_time=next_date,
                end_time=next_date + duration,
                category=base_block.category,
                recurrence=None  # Don't apply recurrence to instances
            )
            
            # Check for conflicts before creating
            try:
                self._validate_no_conflicts(recurring_block)
                self.storage.save_timeblock(recurring_block)
                instances_created += 1
            except ValueError:
                # Skip conflicting instances
                pass
            
            current_date = next_date

    def _delete_recurrence_instances(self, base_timeblock_id: str):
        """Delete all instances created from a recurring time block"""
        base_block = self.storage.get_timeblock(base_timeblock_id)
        if not base_block:
            return
        
        all_blocks = self.storage.get_all_timeblocks()
        
        # Find blocks with similar title (recurring instances)
        recurring_title = f"{base_block.title} (Recurring)"
        
        for block in all_blocks:
            if block.title == recurring_title and block.id != base_timeblock_id:
                self.storage.delete_timeblock(block.id)

    def _get_week_summary(self, weekly_schedule: Dict[str, List[TimeBlock]]) -> Dict[str, Any]:
        """Generate summary statistics for the week"""
        total_blocks = sum(len(day_blocks) for day_blocks in weekly_schedule.values())
        total_minutes = sum(
            block.duration_minutes() 
            for day_blocks in weekly_schedule.values() 
            for block in day_blocks
        )
        
        # Count by category
        category_counts = {}
        for day_blocks in weekly_schedule.values():
            for block in day_blocks:
                category_counts[block.category] = category_counts.get(block.category, 0) + 1
        
        return {
            "total_blocks": total_blocks,
            "total_hours": round(total_minutes / 60, 2),
            "category_breakdown": category_counts,
            "busiest_day": max(weekly_schedule.keys(), key=lambda day: len(weekly_schedule[day])),
            "average_blocks_per_day": round(total_blocks / 7, 1)
        }

# Global timetable manager instance
timetable_manager = TimetableManager()