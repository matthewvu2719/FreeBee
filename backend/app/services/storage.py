"""
JSON-based data persistence layer for Gator Time backend
"""
import json
import os
from typing import List, Dict, Any, Optional, Type, TypeVar
from pathlib import Path
from datetime import datetime
from pydantic import BaseModel

from ..models.timeblock import TimeBlock
from ..models.event import Event
from ..models.freetime import FreeTimeSlot
from ..models.ocr import OCRResult

T = TypeVar('T', bound=BaseModel)

class JSONStorage:
    """JSON file-based storage for Pydantic models"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize storage files
        self.timeblocks_file = self.data_dir / "timeblocks.json"
        self.events_file = self.data_dir / "events.json"
        self.freetime_file = self.data_dir / "freetime.json"
        self.ocr_results_file = self.data_dir / "ocr_results.json"
        
        # Ensure files exist
        for file_path in [self.timeblocks_file, self.events_file, self.freetime_file, self.ocr_results_file]:
            if not file_path.exists():
                self._write_json(file_path, [])

    def _read_json(self, file_path: Path) -> List[Dict[str, Any]]:
        """Read JSON data from file with error handling"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error reading {file_path}: {e}")
            return []

    def _write_json(self, file_path: Path, data: List[Dict[str, Any]]) -> None:
        """Write JSON data to file with error handling"""
        try:
            # Create backup
            if file_path.exists():
                backup_path = file_path.with_suffix('.json.bak')
                file_path.rename(backup_path)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
                
        except Exception as e:
            print(f"Error writing {file_path}: {e}")
            # Restore backup if write failed
            backup_path = file_path.with_suffix('.json.bak')
            if backup_path.exists():
                backup_path.rename(file_path)
            raise

    # TimeBlock operations
    def save_timeblock(self, timeblock: TimeBlock) -> TimeBlock:
        """Save a time block to storage"""
        data = self._read_json(self.timeblocks_file)
        
        # Remove existing timeblock with same ID
        data = [item for item in data if item.get('id') != timeblock.id]
        
        # Add new timeblock
        data.append(timeblock.to_dict())
        
        self._write_json(self.timeblocks_file, data)
        return timeblock

    def get_timeblock(self, timeblock_id: str) -> Optional[TimeBlock]:
        """Get a time block by ID"""
        data = self._read_json(self.timeblocks_file)
        for item in data:
            if item.get('id') == timeblock_id:
                return TimeBlock.from_dict(item)
        return None

    def get_all_timeblocks(self) -> List[TimeBlock]:
        """Get all time blocks"""
        data = self._read_json(self.timeblocks_file)
        return [TimeBlock.from_dict(item) for item in data]

    def delete_timeblock(self, timeblock_id: str) -> bool:
        """Delete a time block by ID"""
        data = self._read_json(self.timeblocks_file)
        original_length = len(data)
        data = [item for item in data if item.get('id') != timeblock_id]
        
        if len(data) < original_length:
            self._write_json(self.timeblocks_file, data)
            return True
        return False

    # Event operations
    def save_event(self, event: Event) -> Event:
        """Save an event to storage"""
        data = self._read_json(self.events_file)
        
        # Remove existing event with same ID
        data = [item for item in data if item.get('id') != event.id]
        
        # Add new event
        data.append(event.to_dict())
        
        self._write_json(self.events_file, data)
        return event

    def get_event(self, event_id: str) -> Optional[Event]:
        """Get an event by ID"""
        data = self._read_json(self.events_file)
        for item in data:
            if item.get('id') == event_id:
                return Event.from_dict(item)
        return None

    def get_all_events(self) -> List[Event]:
        """Get all events"""
        data = self._read_json(self.events_file)
        return [Event.from_dict(item) for item in data]

    def delete_event(self, event_id: str) -> bool:
        """Delete an event by ID"""
        data = self._read_json(self.events_file)
        original_length = len(data)
        data = [item for item in data if item.get('id') != event_id]
        
        if len(data) < original_length:
            self._write_json(self.events_file, data)
            return True
        return False

    # FreeTimeSlot operations
    def save_freetime_slots(self, slots: List[FreeTimeSlot]) -> List[FreeTimeSlot]:
        """Save free time slots (replaces all existing slots)"""
        data = [slot.to_dict() for slot in slots]
        self._write_json(self.freetime_file, data)
        return slots

    def get_freetime_slots(self) -> List[FreeTimeSlot]:
        """Get all free time slots"""
        data = self._read_json(self.freetime_file)
        return [FreeTimeSlot.from_dict(item) for item in data]

    # OCR Results operations
    def save_ocr_result(self, result: OCRResult) -> OCRResult:
        """Save an OCR result to storage"""
        data = self._read_json(self.ocr_results_file)
        
        # Remove existing result with same document_id
        data = [item for item in data if item.get('document_id') != result.document_id]
        
        # Add new result
        data.append(result.to_dict())
        
        self._write_json(self.ocr_results_file, data)
        return result

    def get_ocr_result(self, document_id: str) -> Optional[OCRResult]:
        """Get an OCR result by document ID"""
        data = self._read_json(self.ocr_results_file)
        for item in data:
            if item.get('document_id') == document_id:
                return OCRResult.from_dict(item)
        return None

    def get_all_ocr_results(self) -> List[OCRResult]:
        """Get all OCR results"""
        data = self._read_json(self.ocr_results_file)
        return [OCRResult.from_dict(item) for item in data]

    # Utility methods
    def backup_data(self) -> str:
        """Create a backup of all data files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self.data_dir / f"backup_{timestamp}"
        backup_dir.mkdir(exist_ok=True)
        
        for file_path in [self.timeblocks_file, self.events_file, self.freetime_file, self.ocr_results_file]:
            if file_path.exists():
                backup_file = backup_dir / file_path.name
                backup_file.write_text(file_path.read_text())
        
        return str(backup_dir)

    def clear_all_data(self) -> None:
        """Clear all stored data (for testing purposes)"""
        for file_path in [self.timeblocks_file, self.events_file, self.freetime_file, self.ocr_results_file]:
            self._write_json(file_path, [])

# Global storage instance
storage = JSONStorage()