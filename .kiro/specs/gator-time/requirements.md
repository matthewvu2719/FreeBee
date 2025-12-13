# Requirements Document

## Introduction

Gator Time is an AI-powered scheduling application that creates a unified timetable for users by combining manual input and OCR-based extraction from various sources. The system automatically calculates free time slots, detects conflicts, suggests optimal placements for new events, and provides intelligent time-management recommendations. The goal is to reduce cognitive load in planning by acting as a personal time intelligence layer.

## Glossary

- **Gator_Time_System**: The complete AI-powered scheduling application
- **Base_Timetable**: The user's primary weekly schedule containing all fixed commitments
- **Time_Block**: A continuous period of time with a label, start time, end time, and category
- **Free_Time_Slot**: Any unoccupied time block that meets minimum duration requirements
- **Event**: A new activity the user wants to add to their schedule
- **OCR_Service**: Optical Character Recognition service that extracts schedule data from images and PDFs
- **Conflict**: When a new event overlaps with existing time blocks in the base timetable
- **Duration_Intelligence**: AI system that suggests realistic durations for events based on type and context
- **Activity_Recommendation_Service**: AI system that uses external APIs to suggest events, classes, and activities that match user's free time slots
- **Shared_Availability_Link**: Secure link that allows multiple users to view and sync overlapping free time slots for mutual scheduling


## Requirements

### Requirement 1

**User Story:** As a user, I want to create and manage my base timetable manually, so that I can establish my core weekly schedule.

#### Acceptance Criteria

1. WHEN a user creates a new time block, THE Gator_Time_System SHALL store the title, start time, end time, recurrence pattern, and category
2. WHEN a user edits an existing time block, THE Gator_Time_System SHALL update the stored information and recalculate dependent free time slots
3. WHEN a user deletes a time block, THE Gator_Time_System SHALL remove it from the base timetable and update free time calculations
4. WHEN displaying the weekly grid, THE Gator_Time_System SHALL show all time blocks with their titles and time ranges
5. WHEN a user sets recurrence for a time block, THE Gator_Time_System SHALL apply the pattern to future weeks automatically

### Requirement 2

**User Story:** As a user, I want to import schedule data from images and PDFs using OCR, so that I can quickly digitize existing schedules without manual entry.

#### Acceptance Criteria

1. WHEN a user uploads an image or PDF, THE OCR_Service SHALL extract dates, times, titles, and recurrence patterns from the document
2. WHEN OCR processing completes, THE Gator_Time_System SHALL present extracted data to the user for confirmation before adding to the base timetable
3. WHEN OCR extraction fails to identify required fields, THE Gator_Time_System SHALL prompt the user to provide missing information
4. WHEN a user confirms OCR-extracted data, THE Gator_Time_System SHALL convert the information into structured time blocks
5. WHEN OCR processing takes longer than expected, THE Gator_Time_System SHALL provide progress feedback to the user

### Requirement 3

**User Story:** As a user, I want the system to automatically calculate my free time slots, so that I can see when I'm available without manual analysis.

#### Acceptance Criteria

1. WHEN the base timetable changes, THE Gator_Time_System SHALL recalculate all free time slots immediately
2. WHEN calculating free time, THE Gator_Time_System SHALL respect user-configured day boundaries and minimum slot duration
3. WHEN displaying free time, THE Gator_Time_System SHALL show visual blocks on the weekly view and total hours per day
4. WHEN free time slots are shorter than the minimum duration, THE Gator_Time_System SHALL exclude them from available slots
5. WHEN no free time exists on a day, THE Gator_Time_System SHALL clearly indicate the day is fully booked

### Requirement 4

**User Story:** As a user, I want to add new events to my schedule with conflict detection, so that I can avoid double-booking myself. I can do this manually or take photo of flyers, events and the app will extract the time info from those using ocr. Then it will decide and suggest

#### Acceptance Criteria

1. WHEN a user adds a new event, THE Gator_Time_System SHALL check for conflicts against all existing time blocks
2. WHEN a conflict is detected, THE Gator_Time_System SHALL explain the conflict clearly and suggest alternative time slots
3. WHEN no conflicts exist, THE Gator_Time_System SHALL suggest the best-fit primary time slot and at least one backup slot
4. WHEN a user accepts a suggested time slot, THE Gator_Time_System SHALL add the event to the base timetable and update free time calculations
5. WHEN multiple compatible slots exist, THE Gator_Time_System SHALL rank suggestions based on user preferences and schedule optimization

### Requirement 5

**User Story:** As a user, I want the system to suggest realistic durations for events, so that I can plan more accurately without guessing time requirements.

#### Acceptance Criteria

1. WHEN a user adds an event without specifying duration, THE Duration_Intelligence SHALL suggest a realistic duration based on event type
2. WHEN duration suggestions are provided, THE Gator_Time_System SHALL allow users to accept, modify, or override the suggestion
3. WHEN an event type has no historical data, THE Duration_Intelligence SHALL use default heuristics appropriate to the event category
4. WHEN a user consistently modifies suggested durations, THE Duration_Intelligence SHALL learn from the pattern for future suggestions
5. WHEN duration suggestions are clearly inappropriate, THE Gator_Time_System SHALL allow immediate manual override without confirmation steps

### Requirement 6

**User Story:** As a user, I want to process events from various input methods including OCR and natural language, so that I can add events in the most convenient way.

#### Acceptance Criteria

1. WHEN a user uploads an event flyer or invitation, THE OCR_Service SHALL extract event details including title, date, time, and duration
2. WHEN a user enters natural language input, THE Gator_Time_System SHALL parse the text to identify event parameters
3. WHEN event details are incomplete after processing, THE Gator_Time_System SHALL prompt for missing required information
4. WHEN processing natural language like "Add a 2-hour study session this week", THE Gator_Time_System SHALL identify duration and time constraints
5. WHEN multiple interpretation options exist, THE Gator_Time_System SHALL present alternatives for user selection

### Requirement 7

**User Story:** As a user, I want to store and serialize my schedule data securely, so that my information is preserved and protected.

#### Acceptance Criteria

1. WHEN storing schedule data, THE Gator_Time_System SHALL encode all timetable information using JSON format
2. WHEN user data is transmitted, THE Gator_Time_System SHALL encrypt the data in transit using secure protocols
3. WHEN schedule data is stored, THE Gator_Time_System SHALL encrypt the data at rest to protect user privacy
4. WHEN a user requests data export, THE Gator_Time_System SHALL provide schedule information in a standard format
5. WHEN data corruption is detected, THE Gator_Time_System SHALL attempt recovery and notify the user of any data loss


### Requirement 8

**User Story:** As a user, I want AI-powered activity recommendations for my free time slots, so that I can discover relevant events, classes, and activities that fit my schedule.

#### Acceptance Criteria

1. WHEN a user requests activity suggestions, THE Activity_Recommendation_Service SHALL query external APIs for events and classes matching available time slots
2. WHEN external API data is retrieved, THE Gator_Time_System SHALL filter suggestions based on user preferences, location, and free time duration
3. WHEN displaying activity suggestions, THE Gator_Time_System SHALL show event details, duration, location, and compatibility with available slots
4. WHEN a user selects a suggested activity, THE Gator_Time_System SHALL add it to the schedule using the standard event placement workflow
5. WHEN no suitable activities are found, THE Gator_Time_System SHALL suggest alternative time slots or broader search criteria

### Requirement 9

**User Story:** As a user, I want to share my availability with others through secure links, so that we can coordinate schedules and find mutual free time.

#### Acceptance Criteria

1. WHEN a user generates a sharing link, THE Gator_Time_System SHALL create a secure, time-limited URL that exposes only free time slots
2. WHEN another user accesses a shared link, THE Gator_Time_System SHALL display the overlapping free time between both users' schedules
3. WHEN multiple users view the same shared link, THE Gator_Time_System SHALL calculate and highlight mutual availability periods
4. WHEN a user revokes a sharing link, THE Gator_Time_System SHALL immediately disable access and notify affected users
5. WHEN shared scheduling occurs, THE Gator_Time_System SHALL allow collaborative event creation in mutually available time slots