# Implementation Plan

- [x] 1. Set up project structure and development environment





  - [x] 1.1 Initialize Python FastAPI backend project


    - Create FastAPI project structure with routers, models, services directories
    - Set up virtual environment and install dependencies (FastAPI, Pydantic, PaddleOCR, ERNIE SDK)
    - Configure pytest and Hypothesis for testing
    - _Requirements: 1.1, 7.1_

  - [x] 1.2 Initialize React Native frontend project


    - Create React Native project with TypeScript configuration
    - Set up navigation, state management, and API client structure
    - Install testing dependencies (Jest, fast-check, Detox)
    - _Requirements: 1.4, 3.3_

  - [x] 1.3 Define shared data models and interfaces


    - Create Pydantic models for Python backend (TimeBlock, Event, FreeTimeSlot, OCRResult)
    - Define corresponding TypeScript interfaces for React Native frontend
    - Set up API contract and response schemas
    - _Requirements: 1.1, 7.1_

- [ ] 2. Implement Python backend data models
  - [ ] 2.1 Create Pydantic TimeBlock model
    - Write TimeBlock Pydantic model with datetime validation
    - Implement custom validators for time ranges and recurrence patterns
    - Add JSON serialization methods
    - _Requirements: 1.1_

  - [ ]* 2.2 Write Hypothesis property test for time block persistence
    - **Property 1: Time block persistence integrity**
    - **Validates: Requirements 1.1**

  - [ ] 2.3 Create Event and scheduling models
    - Write Event Pydantic model with duration and constraint fields
    - Create SchedulingRequest and SchedulingResponse models
    - Implement validation for event parameters
    - _Requirements: 4.1, 5.1_

  - [ ] 2.4 Create FreeTimeSlot and OCRResult models
    - Write FreeTimeSlot model with time range and scoring
    - Create OCRResult model for PaddleOCR output processing
    - Add confidence score validation and field mapping
    - _Requirements: 3.1, 2.1_

- [ ] 3. Implement FastAPI backend storage and serialization
  - [ ] 3.1 Create JSON data persistence layer
    - Write JSON file-based storage for timetables and events
    - Implement Pydantic model serialization/deserialization
    - Add file I/O error handling and data validation
    - _Requirements: 7.1_

  - [ ]* 3.2 Write Hypothesis property test for serialization round-trip
    - **Property 15: Data serialization round-trip**
    - **Validates: Requirements 7.1**

  - [ ] 3.3 Implement FastAPI CRUD endpoints
    - Create FastAPI routers for timetable operations (GET, POST, PUT, DELETE)
    - Implement request/response validation using Pydantic models
    - Add error handling and HTTP status codes
    - _Requirements: 1.1, 1.2, 1.3_

  - [ ]* 3.4 Write Hypothesis property test for schedule modification consistency
    - **Property 2: Schedule modification consistency**
    - **Validates: Requirements 1.2, 1.3**

- [ ] 4. Implement TimetableManager component
  - [ ] 4.1 Create TimetableManager class
    - Write timetable CRUD operations with validation
    - Implement recurrence pattern application logic
    - _Requirements: 1.1, 1.2, 1.3, 1.5_

  - [ ]* 4.2 Write property test for recurrence pattern application
    - **Property 3: Recurrence pattern application**
    - **Validates: Requirements 1.5**

  - [ ] 4.3 Implement timetable display functionality
    - Write weekly grid rendering with time block information
    - Implement display formatting for titles and time ranges
    - _Requirements: 1.4_

  - [ ]* 4.4 Write property test for display completeness
    - **Property 4: Display completeness**
    - **Validates: Requirements 1.4**

- [ ] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement SchedulingEngine component
  - [ ] 6.1 Create free time calculation engine
    - Write algorithm to calculate free time slots from timetable
    - Implement day boundary and minimum duration filtering
    - _Requirements: 3.1, 3.2, 3.4_

  - [ ]* 6.2 Write property test for free time calculation accuracy
    - **Property 7: Free time calculation accuracy**
    - **Validates: Requirements 3.1, 3.2, 3.4**

  - [ ] 6.3 Implement conflict detection system
    - Write conflict detection algorithm for new events
    - Implement overlap analysis and conflict classification
    - _Requirements: 4.1_

  - [ ]* 6.4 Write property test for conflict detection completeness
    - **Property 9: Conflict detection completeness**
    - **Validates: Requirements 4.1**

  - [ ] 6.5 Create event placement suggestion system
    - Write algorithm to rank compatible time slots
    - Implement primary and backup slot selection
    - _Requirements: 4.3, 4.5_

  - [ ]* 6.6 Write property test for scheduling suggestion quality
    - **Property 10: Scheduling suggestion quality**
    - **Validates: Requirements 4.3, 4.5**

- [ ] 7. Implement free time display and event placement
  - [ ] 7.1 Create free time display functionality
    - Write visual block rendering for free time slots
    - Implement total hours calculation per day
    - _Requirements: 3.3_

  - [ ]* 7.2 Write property test for free time display completeness
    - **Property 8: Free time display completeness**
    - **Validates: Requirements 3.3**

  - [ ] 7.3 Implement event placement workflow
    - Write event acceptance and timetable integration
    - Implement automatic free time recalculation after placement
    - _Requirements: 4.4_

  - [ ]* 7.4 Write property test for event placement workflow
    - **Property 11: Event placement workflow**
    - **Validates: Requirements 4.4**

- [ ] 8. Implement ERNIE-powered duration intelligence
  - [ ] 8.1 Create ERNIE duration suggestion service
    - Use ERNIE for event type classification and duration estimation
    - Implement machine learning-based duration prediction
    - Create fallback heuristics for unknown event types
    - _Requirements: 5.1, 5.3_

  - [ ]* 8.2 Write Hypothesis property test for duration intelligence accuracy
    - **Property 12: Duration intelligence accuracy**
    - **Validates: Requirements 5.1, 5.3, 5.4**

  - [ ] 8.3 Create FastAPI duration intelligence endpoints
    - Write FastAPI endpoints for duration suggestions and user feedback
    - Implement learning system that adapts to user modifications
    - Add override mechanisms for manual duration specification
    - _Requirements: 5.2, 5.4, 5.5_

  - [ ]* 8.4 Write Hypothesis property test for duration suggestion flexibility
    - **Property 13: Duration suggestion flexibility**
    - **Validates: Requirements 5.2, 5.5**

- [ ] 9. Implement PaddleOCR processing service
  - [ ] 9.1 Create PaddleOCR integration
    - Set up PaddleOCR Python library for image and PDF processing
    - Write OCR service class with text extraction and confidence scoring
    - Implement date/time pattern recognition using regex
    - _Requirements: 2.1, 6.1_

  - [ ]* 9.2 Write Hypothesis property test for OCR extraction and conversion
    - **Property 5: OCR extraction and conversion**
    - **Validates: Requirements 2.1, 2.4, 6.1**

  - [ ] 9.3 Create FastAPI OCR endpoints
    - Write FastAPI endpoints for image/PDF upload and processing
    - Implement OCR result confirmation workflow with user validation
    - Add conversion from OCR results to TimeBlock models
    - _Requirements: 2.2, 2.4_

  - [ ]* 9.4 Write Hypothesis property test for OCR confirmation workflow
    - **Property 6: OCR confirmation workflow**
    - **Validates: Requirements 2.2**

  - [ ] 9.5 Implement OCR error handling
    - Add fallback mechanisms for low-confidence OCR results
    - Create prompting system for missing schedule information
    - Implement manual input alternatives when OCR fails
    - _Requirements: 2.3_

- [ ] 10. Implement ERNIE natural language processing
  - [ ] 10.1 Create ERNIE integration service
    - Set up ERNIE SDK for natural language understanding
    - Write NLP service for event parameter extraction from text
    - Implement intent recognition and entity extraction
    - _Requirements: 6.2, 6.3_

  - [ ]* 10.2 Write Hypothesis property test for natural language parsing
    - **Property 14: Natural language parsing**
    - **Validates: Requirements 6.2, 6.3**

  - [ ] 10.3 Create FastAPI NLP endpoints
    - Write FastAPI endpoints for natural language event processing
    - Implement multi-input processing (manual, OCR, NLP)
    - Add disambiguation logic for multiple interpretation options
    - _Requirements: 6.5_

  - [ ] 10.4 Implement common NLP patterns
    - Create ERNIE prompts for common scheduling patterns
    - Handle examples like "Add a 2-hour study session this week"
    - Extract duration, time constraints, and event details
    - _Requirements: 6.4_

- [ ] 11. Implement ActivityRecommendationService with external APIs
  - [ ] 11.1 Create external API integration service
    - Set up API clients for event/activity providers (Eventbrite, Meetup, local services)
    - Implement API rate limiting and error handling
    - Create activity data normalization and mapping
    - _Requirements: 8.1, 8.2_

  - [ ] 11.2 Create ERNIE-powered activity matching
    - Use ERNIE to analyze user preferences and activity descriptions
    - Implement intelligent filtering based on free time slots and user interests
    - Create compatibility scoring for activity suggestions
    - _Requirements: 8.2, 8.3_

  - [ ]* 11.3 Write Hypothesis property test for activity recommendation relevance
    - **Property 17: Activity recommendation relevance**
    - **Validates: Requirements 8.1, 8.2**

  - [ ] 11.4 Create FastAPI activity recommendation endpoints
    - Write endpoints for activity suggestion requests and user feedback
    - Implement activity selection and scheduling integration
    - Add fallback suggestions when no activities match
    - _Requirements: 8.4, 8.5_

- [ ] 12. Implement SharedAvailabilityManager for collaborative scheduling
  - [ ] 12.1 Create secure link generation system
    - Implement secure token generation for shared availability links
    - Create link expiration and permission management
    - Add user authentication for shared schedule access
    - _Requirements: 9.1, 9.4_

  - [ ] 12.2 Implement mutual free time calculation
    - Write algorithm to calculate overlapping free time between multiple users
    - Create privacy-preserving schedule comparison (free time only)
    - Implement real-time updates when shared schedules change
    - _Requirements: 9.2, 9.3_

  - [ ]* 12.3 Write Hypothesis property tests for shared availability
    - **Property 18: Shared availability privacy**
    - **Property 19: Mutual free time calculation**
    - **Validates: Requirements 9.1, 9.2, 9.3, 9.4**

  - [ ] 12.4 Create FastAPI shared scheduling endpoints
    - Write endpoints for link generation, access, and revocation
    - Implement collaborative event creation in shared time slots
    - Add notification system for shared schedule updates
    - _Requirements: 9.5_

- [ ] 13. Implement data export functionality
  - [ ] 13.1 Create export system
    - Write data export in standard format
    - Implement export validation and error handling
    - _Requirements: 7.4_

  - [ ]* 13.2 Write property test for data export format compliance
    - **Property 16: Data export format compliance**
    - **Validates: Requirements 7.4**

- [ ] 14. React Native frontend implementation
  - [ ] 14.1 Create React Native UI components
    - Build timetable grid component with time block display
    - Create event creation forms and OCR upload interface (camera integration for flyers)
    - Implement activity suggestion display and shared availability screens
    - Add navigation between screens (timetable, add event, suggestions, share, settings)
    - _Requirements: 1.4, 3.3, 8.3, 9.2_

  - [ ] 14.2 Implement React Native API integration
    - Create API client for FastAPI backend communication
    - Implement state management for timetable and event data
    - Add error handling and loading states for API calls
    - _Requirements: All_

  - [ ]* 14.3 Write fast-check property tests for frontend
    - Create property tests for data transformation and API integration
    - Test React Native component behavior with various data inputs
    - Validate frontend-backend data consistency
    - _Requirements: All_

- [ ] 15. Integration and system testing
  - [ ] 15.1 Wire FastAPI backend components together
    - Integrate all FastAPI routers and services
    - Set up FastAPI application with middleware and error handling
    - Configure CORS for React Native frontend communication
    - _Requirements: All_

  - [ ]* 15.2 Write end-to-end integration tests
    - Create pytest integration tests for complete API workflows
    - Test React Native to FastAPI communication using Detox
    - Validate complete user scenarios from upload to scheduling
    - _Requirements: All_

- [ ] 16. Final Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.