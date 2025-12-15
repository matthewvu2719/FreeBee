"""
Novita AI ERNIE Service - ERNIE via OpenAI-compatible API
Much simpler than Baidu's ERNIE SDK!
"""
from openai import OpenAI
import os
import json
from typing import Dict, Any, List, Optional
import re

class NovitaERNIEService:
    """
    Novita AI ERNIE service using ERNIE 4.5 model
    OpenAI-compatible API makes this super simple!
    """
    
    def __init__(self, api_key: str = None, base_url: str = None, model: str = None):
        """
        Initialize Novita AI ERNIE service
        
        Args:
            api_key: Novita API key (from env if not provided)
            base_url: Novita API base URL (from env if not provided)
            model: ERNIE model to use (from env if not provided)
        """
        self.api_key = api_key or os.getenv("NOVITA_API_KEY", "")
        self.base_url = base_url or os.getenv("NOVITA_BASE_URL", "https://api.novita.ai/openai")
        self.model = model or os.getenv("NOVITA_ERNIE_MODEL", "baidu/ernie-4.5-21B-a3b-thinking")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    async def suggest_duration(self, event_title: str, event_type: str = None, context: str = None) -> int:
        """
        Suggest duration in minutes based on event title and type using ERNIE AI
        
        Args:
            event_title: Title of the event
            event_type: Type/category of event (optional)
            context: Additional context (optional)
            
        Returns:
            Suggested duration in minutes
        """
        try:
            # Build prompt for ERNIE
            prompt = f"""Given an event titled "{event_title}" """
            if event_type:
                prompt += f"of type '{event_type}' "
            if context:
                prompt += f"with context: {context} "
            
            prompt += """\n\nSuggest a reasonable duration in minutes. 
Consider typical durations for similar events.
Respond with ONLY a number (the duration in minutes), nothing else."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,
                temperature=0.3  # Low temperature for consistent suggestions
            )
            
            result = response.choices[0].message.content.strip()
            
            # Extract number from response
            numbers = re.findall(r'\d+', result)
            if numbers:
                duration = int(numbers[0])
                # Validate reasonable range (15 min to 8 hours)
                if 15 <= duration <= 480:
                    return duration
            
            # Fallback to heuristic
            return self._heuristic_duration(event_title, event_type)
            
        except Exception as e:
            print(f"Duration suggestion error: {str(e)}")
            return self._heuristic_duration(event_title, event_type)
    
    def _heuristic_duration(self, event_title: str, event_type: str = None) -> int:
        """Fallback heuristic for duration suggestion"""
        title_lower = event_title.lower()
        
        # Common patterns
        duration_mappings = {
            "class": 90, "lecture": 90, "meeting": 60,
            "study": 120, "workout": 60, "gym": 60,
            "appointment": 30, "break": 15, "lunch": 45,
            "dinner": 60, "commute": 30, "shopping": 90
        }
        
        for key, duration in duration_mappings.items():
            if key in title_lower:
                return duration
        
        # Check for time indicators
        if any(word in title_lower for word in ["quick", "brief", "short"]):
            return 30
        elif any(word in title_lower for word in ["long", "extended"]):
            return 180
        
        return 60  # Default 1 hour
    
    async def parse_natural_language(self, text: str) -> Dict[str, Any]:
        """
        Parse natural language input to extract event parameters using ERNIE
        
        Args:
            text: Natural language description
            
        Returns:
            Dictionary with extracted parameters
        """
        try:
            prompt = f"""Parse this event description and extract structured information:
"{text}"

Extract and return ONLY a JSON object with these fields:
- title: event title (string)
- duration: duration in minutes (number)
- day: day of week if mentioned (string or null)
- time: preferred time if mentioned (string or null)
- category: event category (string)

Example response: {{"title": "Math Class", "duration": 90, "day": "Monday", "time": "9:00 AM", "category": "education"}}

Respond with ONLY the JSON object, no other text."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling assistant that extracts structured data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            # Try to parse JSON from response
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group(0))
                return {
                    "title": data.get("title", "New Event"),
                    "duration": data.get("duration", 60),
                    "day": data.get("day"),
                    "time": data.get("time"),
                    "category": data.get("category", "general"),
                    "confidence": 0.85
                }
            
            # Fallback to heuristic parsing
            return self._heuristic_parse(text)
            
        except Exception as e:
            print(f"NLP parsing error: {str(e)}")
            return self._heuristic_parse(text)
    
    def _heuristic_parse(self, text: str) -> Dict[str, Any]:
        """Fallback heuristic for natural language parsing"""
        result = {
            "title": "New Event",
            "duration": 60,
            "day": None,
            "time": None,
            "category": "general",
            "confidence": 0.5
        }
        
        # Extract day of week
        days_pattern = r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b'
        day_match = re.search(days_pattern, text, re.IGNORECASE)
        if day_match:
            result["day"] = day_match.group(0)
        
        # Extract time
        time_pattern = r'\b(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?\b'
        time_match = re.search(time_pattern, text)
        if time_match:
            result["time"] = time_match.group(0)
        
        # Extract duration
        duration_pattern = r'(\d+)\s*(hour|hours|hr|hrs|minute|minutes|min|mins)'
        duration_match = re.search(duration_pattern, text, re.IGNORECASE)
        if duration_match:
            number = int(duration_match.group(1))
            unit = duration_match.group(2).lower()
            if 'hour' in unit or 'hr' in unit:
                result["duration"] = number * 60
            else:
                result["duration"] = number
        
        # Extract title (simple heuristic)
        trigger_words = ["add", "schedule", "create", "book"]
        for trigger in trigger_words:
            if trigger in text.lower():
                parts = text.split(trigger, 1)
                if len(parts) > 1:
                    title_text = parts[1].strip()
                    # Remove time/day info
                    title_text = re.sub(days_pattern, '', title_text, flags=re.IGNORECASE)
                    title_text = re.sub(time_pattern, '', title_text)
                    title_text = re.sub(duration_pattern, '', title_text, flags=re.IGNORECASE)
                    title_text = title_text.strip(' ,.-')
                    if title_text:
                        result["title"] = title_text[:50]
                break
        
        return result
    
    async def analyze_schedule_conflicts(self, 
                                       proposed_event: Dict[str, Any],
                                       existing_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze potential conflicts and provide intelligent suggestions
        
        Args:
            proposed_event: Event to be scheduled
            existing_events: List of existing events
            
        Returns:
            Analysis with conflict detection and suggestions
        """
        try:
            # Build context for ERNIE
            prompt = f"""Analyze this scheduling scenario:

Proposed Event: {proposed_event.get('title')} at {proposed_event.get('start_time')} for {proposed_event.get('duration')} minutes

Existing Events:
"""
            for event in existing_events[:5]:  # Limit to 5 for context
                prompt += f"- {event.get('title')} at {event.get('start_time')}\n"
            
            prompt += """\nProvide:
1. Are there any conflicts? (yes/no)
2. If yes, suggest alternative times
3. Rate the proposed time (1-10)

Respond in JSON format: {"has_conflict": bool, "alternatives": [times], "rating": number, "reason": string}"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.5
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse JSON response
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            
            return {
                "has_conflict": False,
                "alternatives": [],
                "rating": 7,
                "reason": "No analysis available"
            }
            
        except Exception as e:
            print(f"Conflict analysis error: {str(e)}")
            return {
                "has_conflict": False,
                "alternatives": [],
                "rating": 5,
                "reason": f"Error: {str(e)}"
            }
    
    async def suggest_event_category(self, event_title: str, event_description: str = None) -> str:
        """
        Suggest appropriate category for an event using ERNIE
        
        Args:
            event_title: Title of the event
            event_description: Optional description
            
        Returns:
            Suggested category
        """
        try:
            prompt = f"""Categorize this event: "{event_title}" """
            if event_description:
                prompt += f"Description: {event_description} "
            
            prompt += """\n\nChoose ONE category from: education, work, fitness, social, personal, health, entertainment, other

Respond with ONLY the category name, nothing else."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=20,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip().lower()
            
            # Extract category
            categories = ["education", "work", "fitness", "social", "personal", "health", "entertainment", "other"]
            
            for category in categories:
                if category in result:
                    return category
            
            return "other"
            
        except Exception as e:
            print(f"Category suggestion error: {str(e)}")
            return "other"


# Global instance
novita_ernie_service = NovitaERNIEService()
