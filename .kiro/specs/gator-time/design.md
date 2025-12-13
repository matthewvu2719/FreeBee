# Gator Time Design Document

## Overview

Gator Time is an AI-powered scheduling application that serves as a personal time intelligence layer. The system combines manual schedule input with OCR-based extraction from images and PDFs to create a unified timetable. It automatically calculates free time slots, detects scheduling conflicts, and provides intelligent recommendations for event placement and duration estimation.

The architecture follows a modular design with clear separation between the user interface, business logic, and AI services. The system prioritizes data accuracy, user privacy, and real-time responsiveness in schedule management.

## Architecture

The system follows a layered architecture pattern with specific technology choices:

**Presentation Layer**: React Native mobile application for cross-platform iOS/Android support
**API Layer**: FastAPI (Python) backend providing RESTful endpoints for all client operations
**Business Logic Layer**: Python-based scheduling engine, conflict detection, and free time calculation
**Data Access Layer**: Python data models with JSON serialization for timetable and event persistence
**AI Services Layer**: 
- PaddleOCR for image and PDF text extraction
- ERNIE (Enhanced Representation through kNowledge IntEgration) for natural language processing and duration intelligence
**Security Layer**: FastAPI security middleware for authentication and data encryption

The React Native frontend communicates with the FastAPI backend through HTTP/HTTPS, enabling consistent functionality across mobile platforms while leveraging Python's AI ecosystem for intelligent scheduling features.

## Components and Interfaces

### Core Components

**TimetableManager**: Manages the base timetable, handles CRUD operations for time blocks, and maintains schedule consistency. Interfaces with the storage layer for persistence and the scheduling engine for conflict detection.

**SchedulingEngine**: Performs conflict detection, free time calculation, and event placement optimization. Processes scheduling requests and returns ranked suggestions for event placement.

**OCRProcessor**: Handles image and PDF upload, extracts schedule data using optical character recognition, and converts unstructured data into structured time blocks for user confirmation.

**DurationIntelligence**: Analyzes event types and provides realistic duration suggestions based on heuristics and user patterns. Learns from user modifications to improve future recommendations.

**EventProcessor**: Handles multiple input methods including manual entry, OCR extraction, and natural language processing. Coordinates with other components to validate and place events.

**DataSerializer**: Manages JSON encoding/decoding of schedule data, handles data export/import operations, and ensures data integrity during storage operations.

**ActivityRecommendationService**: Integrates with external APIs to fetch events, classes, and activities. Filters suggestions based on user preferences and free time compatibility. Uses ERNIE for intelligent matching and personalization.

**SharedAvailabilityManager**: Handles secure link generation, user authentication for shared schedules, and mutual free time calculation. Manages privacy settings and link expiration for collaborative scheduling.

### Interface Definitions

**Python Backend Models (Pydantic)**:
```python
class TimeBlock(BaseModel):
    id: str
    title: str
    start_time: datetime
    end_time: datetime
    recurrence: Optional[RecurrencePattern]
    category: str

class SchedulingRequest(BaseModel):
    event: EventDetails
    constraints: Optional[TimeConstraints]
    preferred_slots: Optional[List[TimeSlot]]

class SchedulingResponse(BaseModel):
    primary_slot: TimeSlot
    backup_slots: List[TimeSlot]
    conflicts: List[Conflict]
```

**React Native TypeScript Interfaces**:
```typescript
interface TimeBlock {
  id: string;
  title: string;
  startTime: string; // ISO datetime string
  endTime: string;
  recurrence?: RecurrencePattern;
  category: string;
}

interface APIResponse<T> {
  data: T;
  success: boolean;
  message?: string;
}
```

## Data Models

### Primary Entities

**Timetable**: Contains user ID, collection of time blocks, configuration settings for day boundaries and minimum slot duration, and metadata for last update timestamp.

**TimeBlock**: Represents a scheduled commitment with unique identifier, title, start/end times, optional recurrence pattern, and category classification.

**Event**: Represents a new activity to be scheduled with title, estimated duration, time constraints, priority level, and processing status.

**FreeTimeSlot**: Represents available time with start/end times, duration, and compatibility score for different event types.

**OCRResult**: Contains extracted text data, confidence scores, identified time patterns, and structured field mappings for user confirmation.

**ActivitySuggestion**: Represents external activity recommendations with title, description, duration, location, source API, and compatibility score with user's free time slots.

**SharedAvailabilityLink**: Contains link metadata including expiration time, permissions, participating users, and mutual free time calculations.

### Data Relationships

Time blocks belong to a single timetable and can have recurring instances. Events are processed into time blocks upon confirmation. Free time slots are calculated from the gaps between time blocks. OCR results are temporary entities that convert to time blocks after user validation.

## Error Handling

The system implements comprehensive error handling across all layers:

**OCR Processing Errors**: When OCR fails to extract readable text, the system provides manual input fallback options. When confidence scores are low, the system flags uncertain extractions for user review.

**Scheduling Conflicts**: When events cannot be placed due to conflicts, the system explains the specific overlaps and suggests the nearest available alternatives with clear reasoning.

**Data Validation Errors**: When time blocks have invalid parameters (end time before start time, negative duration), the system prevents creation and provides specific correction guidance.

**Storage Errors**: When data persistence fails, the system maintains in-memory state and retries operations with exponential backoff. Critical data loss scenarios trigger user notifications with recovery options.

**AI Service Errors**: When duration intelligence or natural language processing fails, the system falls back to manual input modes without blocking core functionality.

## Testing Strategy

The testing approach combines unit testing for individual components with property-based testing for universal scheduling rules, using technology-specific testing frameworks.

**Python Backend Testing**:
- Unit tests using pytest for FastAPI endpoints, Pydantic models, and business logic
- Property-based tests using Hypothesis library for scheduling algorithms and data processing
- Integration tests for PaddleOCR and ERNIE AI service interactions
- API testing using FastAPI TestClient for endpoint validation

**React Native Frontend Testing**:
- Unit tests using Jest and React Native Testing Library for components and utilities
- Property-based tests using fast-check library for data transformation and API integration
- End-to-end tests using Detox for complete user workflows
- Mock testing for API calls and external dependencies

**Property-Based Testing Requirements**:
- Python backend uses Hypothesis library for core scheduling logic validation
- React Native frontend uses fast-check library for TypeScript data handling
- Each property-based test runs a minimum of 100 iterations for comprehensive coverage
- Tests are tagged with format: '**Feature: gator-time, Property {number}: {property_text}**'
- Each correctness property is implemented by a single property-based test

The dual approach ensures both concrete functionality and general correctness: unit tests catch specific bugs while property tests verify that fundamental scheduling rules hold across all possible inputs and system states.

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, several properties can be consolidated to eliminate redundancy:

- Time block CRUD operations (1.1, 1.2, 1.3) can be combined into comprehensive persistence properties
- OCR processing properties (2.1, 2.4, 6.1) share similar extraction and conversion logic
- Free time calculation properties (3.1, 3.2, 3.4) can be unified into calculation correctness
- Conflict detection and suggestion properties (4.1, 4.2, 4.3) form a cohesive scheduling workflow
- Duration intelligence properties (5.1, 5.3, 5.4) can be streamlined into suggestion accuracy

### Core Properties

**Property 1: Time block persistence integrity**
*For any* time block with valid title, start time, end time, recurrence pattern, and category, storing then retrieving the block should return identical data
**Validates: Requirements 1.1**

**Property 2: Schedule modification consistency**
*For any* timetable and any valid modification (edit or delete), the operation should update storage and trigger immediate free time recalculation
**Validates: Requirements 1.2, 1.3**

**Property 3: Recurrence pattern application**
*For any* time block with a recurrence pattern, the system should generate future instances that match the specified pattern across all affected weeks
**Validates: Requirements 1.5**

**Property 4: Display completeness**
*For any* timetable, the weekly grid display should contain all time blocks with their complete title and time range information
**Validates: Requirements 1.4**

**Property 5: OCR extraction and conversion**
*For any* document with extractable schedule data, the OCR processing should identify available fields and convert confirmed results into valid time blocks
**Validates: Requirements 2.1, 2.4, 6.1**

**Property 6: OCR confirmation workflow**
*For any* OCR processing result, the system should require user confirmation before adding extracted data to the base timetable
**Validates: Requirements 2.2**

**Property 7: Free time calculation accuracy**
*For any* timetable and configuration settings, calculated free time slots should respect day boundaries, minimum duration requirements, and exclude occupied time periods
**Validates: Requirements 3.1, 3.2, 3.4**

**Property 8: Free time display completeness**
*For any* calculated free time, the display should show visual blocks and accurate total hours per day
**Validates: Requirements 3.3**

**Property 9: Conflict detection completeness**
*For any* new event and existing timetable, the system should identify all time overlaps and classify them as conflicts
**Validates: Requirements 4.1**

**Property 10: Scheduling suggestion quality**
*For any* event without conflicts, the system should provide a ranked primary slot and at least one backup slot based on optimization criteria
**Validates: Requirements 4.3, 4.5**

**Property 11: Event placement workflow**
*For any* accepted time slot suggestion, the system should add the event to the timetable and update all dependent free time calculations
**Validates: Requirements 4.4**

**Property 12: Duration intelligence accuracy**
*For any* event type, the duration suggestion should be realistic and appropriate, using learned patterns when available or default heuristics otherwise
**Validates: Requirements 5.1, 5.3, 5.4**

**Property 13: Duration suggestion flexibility**
*For any* duration suggestion, the system should allow users to accept, modify, or override without unnecessary confirmation steps
**Validates: Requirements 5.2, 5.5**

**Property 14: Natural language parsing**
*For any* natural language event input, the system should extract available parameters and prompt for missing required information
**Validates: Requirements 6.2, 6.3**

**Property 15: Data serialization round-trip**
*For any* valid timetable data, encoding to JSON then decoding should produce equivalent schedule information
**Validates: Requirements 7.1**

**Property 16: Data export format compliance**
*For any* schedule data export request, the system should provide information in a standard, parseable format
**Validates: Requirements 7.4**

**Property 17: Activity recommendation relevance**
*For any* user request for activity suggestions, the system should return activities that match available free time slots and user preferences
**Validates: Requirements 8.1, 8.2**

**Property 18: Shared availability privacy**
*For any* shared availability link, only free time slots should be exposed without revealing specific event details or personal information
**Validates: Requirements 9.1, 9.4**

**Property 19: Mutual free time calculation**
*For any* set of users accessing a shared link, the system should correctly identify and display only the time slots that are free for all participants
**Validates: Requirements 9.2, 9.3**