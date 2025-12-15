"""
ERNIE API Service - Real implementation using Baidu ERNIE Bot API
"""
import httpx
import os
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

class ERNIEService:
    """
    ERNIE service using Baidu ERNIE Bot API
    Easily replaceable with other LLM services (OpenAI, Claude, etc.)
    """
    
    def __init__(self, api_key: str = None, secret_key: str = None):
        """
        Initialize ERNIE service
        
        Args:
            api_key: Baidu API key (from env if not provided)
            secret_key: Baidu Secret key (from env if not provided)
        """
        self.api_key = api_key or os.getenv("BAIDU_API_KEY", "")
        self.secret_key = secret_key or os.getenv("BAIDU_SECRET_KEY", "")
        self.access_token = None
        
        # ERNIE Bot API endpoint
        self.api_url = "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat"
    
    async def _get_access_token(self) -> str:
        """Get Baidu access token for API authentication"""
        if self.access_token:
            return self.access_token
        
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, params=params)
            response.raise_for_status()
            data = response.json()
            self.access_token = data.get("access_token")
            return self.access_token
    
    async def _call_ernie(self, prompt: str, system_prompt: str = None) -> str:
        """
        Call ERNIE Bot API with a prompt
        
        Args:
            prompt: User prompt
            system_prompt: System instruction (optional)
            
        Returns:
            ERNIE's response text
        """
        try:
            access_token = await self._get_access_token()
            
            # Use ERNIE-Bot-turbo model (faster, cheaper)
            url = f"{self.api_url}/eb-instant"
            params = {"access_token": access_token}
            
            messages = []
            if system_prompt:
                messages.append({"role": "user", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "messages": messages,
                "temperature": 0.7,
                "top_p": 0.8,
                "penalty_score": 1.0
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, params=params, json=payload)
                response.raise_for_status()
                result = response.json()
            
            return result.get("result", "")
            
        except Exception as e:
            print(f"ERNIE API Error: {str(e)}")
            return ""
    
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
            
            response = await self._call_ernie(prompt)
            
            # Extract number from response
            import re
            numbers = re.findall(r'\d+', response)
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
            
            response = await self._call_ernie(prompt)
            
            # Try to parse JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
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
        import re
        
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
                    # Take text after trigger, clean it up
                    title_text = parts[1].strip()
                    # Remove time/day info
                    title_text = re.sub(days_pattern, '', title_text, flags=re.IGNORECASE)
                    title_text = re.sub(time_pattern, '', title_text)
                    title_text = re.sub(duration_pattern, '', title_text, flags=re.IGNORECASE)
                    title_text = title_text.strip(' ,.-')
                    if title_text:
                        result["title"] = title_text[:50]  # Limit length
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
            
            response = await self._call_ernie(prompt)
            
            # Parse JSON response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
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
            
            response = await self._call_ernie(prompt)
            
            # Extract category
            categories = ["education", "work", "fitness", "social", "personal", "health", "entertainment", "other"]
            response_lower = response.lower().strip()
            
            for category in categories:
                if category in response_lower:
                    return category
            
            return "other"
            
        except Exception as e:
            print(f"Category suggestion error: {str(e)}")
            return "other"


# Global instance
ernie_service = ERNIEService()
