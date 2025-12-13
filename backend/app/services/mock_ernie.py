"""
Mock ERNIE service for development without ERNIE SDK dependency
"""
from typing import Dict, Any, List
import random
from app.models.event import Event

class MockERNIEService:
    """Mock ERNIE service that simulates AI-powered duration and NLP functionality"""
    
    def __init__(self):
        # Predefined duration suggestions for common event types
        self.duration_mappings = {
            "class": [90, 120, 180],  # 1.5-3 hours
            "lecture": [60, 90, 120],  # 1-2 hours
            "meeting": [30, 60, 90],   # 0.5-1.5 hours
            "study": [60, 120, 180, 240],  # 1-4 hours
            "workout": [30, 45, 60, 90],   # 0.5-1.5 hours
            "appointment": [15, 30, 45, 60],  # 15min-1 hour
            "break": [15, 30, 45],     # 15-45 minutes
            "lunch": [30, 45, 60],     # 30min-1 hour
            "dinner": [45, 60, 90],    # 45min-1.5 hours
            "commute": [15, 30, 45, 60],  # 15min-1 hour
            "shopping": [60, 90, 120], # 1-2 hours
            "social": [120, 180, 240], # 2-4 hours
        }
    
    def suggest_duration(self, event_title: str, event_type: str = None) -> int:
        """
        Suggest duration in minutes based on event title and type
        """
        title_lower = event_title.lower()
        
        # Try to infer type from title if not provided
        if not event_type:
            for key in self.duration_mappings:
                if key in title_lower:
                    event_type = key
                    break
        
        # Get duration suggestions for the event type
        if event_type and event_type.lower() in self.duration_mappings:
            durations = self.duration_mappings[event_type.lower()]
            # Return a weighted random choice (favor middle values)
            weights = [1, 2, 2, 1] if len(durations) == 4 else [1, 2, 1] if len(durations) == 3 else [1, 1]
            return random.choices(durations, weights=weights[:len(durations)])[0]
        
        # Default fallback based on common patterns in title
        if any(word in title_lower for word in ["quick", "brief", "short"]):
            return 30
        elif any(word in title_lower for word in ["long", "extended", "intensive"]):
            return 180
        elif any(word in title_lower for word in ["meeting", "call", "appointment"]):
            return 60
        elif any(word in title_lower for word in ["class", "lecture", "session"]):
            return 90
        else:
            return 60  # Default 1 hour
    
    def parse_natural_language(self, text: str) -> Dict[str, Any]:
        """
        Parse natural language input to extract event parameters
        """
        text_lower = text.lower()
        result = {
            "title": None,
            "duration": None,
            "constraints": {},
            "confidence": 0.8
        }
        
        # Extract duration patterns
        duration_patterns = [
            ("hour", 60), ("hours", 60), ("hr", 60), ("hrs", 60),
            ("minute", 1), ("minutes", 1), ("min", 1), ("mins", 1)
        ]
        
        for pattern, multiplier in duration_patterns:
            if pattern in text_lower:
                # Look for numbers before the time unit
                words = text_lower.split()
                for i, word in enumerate(words):
                    if pattern in word and i > 0:
                        try:
                            number = float(words[i-1])
                            result["duration"] = int(number * multiplier)
                            break
                        except ValueError:
                            continue
        
        # Extract day preferences
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        preferred_days = []
        for day in days:
            if day in text_lower:
                preferred_days.append(day)
        
        if preferred_days:
            result["constraints"]["preferred_days"] = preferred_days
        
        # Extract time preferences
        if "morning" in text_lower:
            result["constraints"]["preferred_time_ranges"] = [
                {"start": "06:00:00", "end": "12:00:00"}
            ]
        elif "afternoon" in text_lower:
            result["constraints"]["preferred_time_ranges"] = [
                {"start": "12:00:00", "end": "18:00:00"}
            ]
        elif "evening" in text_lower:
            result["constraints"]["preferred_time_ranges"] = [
                {"start": "18:00:00", "end": "22:00:00"}
            ]
        
        # Extract title (simple heuristic)
        # Look for quoted text or text after "add" or "schedule"
        if '"' in text:
            start = text.find('"')
            end = text.find('"', start + 1)
            if end > start:
                result["title"] = text[start+1:end]
        else:
            # Simple extraction after trigger words
            trigger_words = ["add", "schedule", "create", "book"]
            for trigger in trigger_words:
                if trigger in text_lower:
                    words = text.split()
                    trigger_index = -1
                    for i, word in enumerate(words):
                        if trigger in word.lower():
                            trigger_index = i
                            break
                    
                    if trigger_index >= 0 and trigger_index < len(words) - 1:
                        # Take next few words as title
                        title_words = []
                        for i in range(trigger_index + 1, min(trigger_index + 4, len(words))):
                            word = words[i]
                            # Stop at time-related words
                            if any(time_word in word.lower() for time_word in ["hour", "minute", "am", "pm", "morning", "afternoon"]):
                                break
                            title_words.append(word)
                        
                        if title_words:
                            result["title"] = " ".join(title_words)
                    break
        
        # If no title extracted, use a generic one
        if not result["title"]:
            result["title"] = "New Event"
        
        return result
    
    def analyze_activity_preferences(self, user_history: List[Event]) -> Dict[str, Any]:
        """
        Analyze user's event history to understand preferences
        """
        if not user_history:
            return {"preferences": {}, "confidence": 0.0}
        
        # Simple analysis of duration patterns
        durations = [event.duration for event in user_history]
        avg_duration = sum(durations) / len(durations)
        
        # Analyze common categories/types
        categories = {}
        for event in user_history:
            # Simple category extraction from title
            title_lower = event.title.lower()
            for category in self.duration_mappings.keys():
                if category in title_lower:
                    categories[category] = categories.get(category, 0) + 1
        
        preferred_category = max(categories.items(), key=lambda x: x[1])[0] if categories else "general"
        
        return {
            "preferences": {
                "average_duration": avg_duration,
                "preferred_category": preferred_category,
                "common_durations": list(set(durations))
            },
            "confidence": min(len(user_history) / 10.0, 1.0)  # More history = higher confidence
        }

# Global instance
mock_ernie_service = MockERNIEService()