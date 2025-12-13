// TypeScript type definitions for Gator Time frontend
// These interfaces match the Python Pydantic models exactly

export type RecurrenceType = 'daily' | 'weekly' | 'monthly';
export type Priority = 'low' | 'medium' | 'high';

export interface RecurrencePattern {
  type: RecurrenceType;
  interval: number;
  end_date?: string; // ISO datetime string
}

export interface TimeRange {
  start: string; // ISO datetime string
  end: string; // ISO datetime string
}

export interface TimeConstraints {
  preferred_days?: string[];
  preferred_time_ranges?: TimeRange[];
  avoid_time_ranges?: TimeRange[];
}

export interface TimeBlock {
  id: string;
  title: string;
  start_time: string; // ISO datetime string
  end_time: string; // ISO datetime string
  recurrence?: RecurrencePattern;
  category: string;
}

export interface TimeBlockCreate {
  title: string;
  start_time: string; // ISO datetime string
  end_time: string; // ISO datetime string
  recurrence?: RecurrencePattern;
  category: string;
}

export interface TimeBlockUpdate {
  title?: string;
  start_time?: string; // ISO datetime string
  end_time?: string; // ISO datetime string
  recurrence?: RecurrencePattern;
  category?: string;
}

export interface Event {
  id?: string;
  title: string;
  duration: number; // minutes
  constraints?: TimeConstraints;
  priority: Priority;
}

export interface TimeSlot {
  start_time: string; // ISO datetime string
  end_time: string; // ISO datetime string
  score: number; // 0-1
}

export interface Conflict {
  conflicting_block_id: string;
  conflicting_block_title: string;
  overlap_start: string; // ISO datetime string
  overlap_end: string; // ISO datetime string
}

export interface SchedulingRequest {
  event: Event;
  constraints?: TimeConstraints;
  preferred_slots?: TimeSlot[];
}

export interface SchedulingResponse {
  primary_slot: TimeSlot;
  backup_slots: TimeSlot[];
  conflicts: Conflict[];
}

export interface FreeTimeSlot {
  start_time: string; // ISO datetime string
  end_time: string; // ISO datetime string
  duration: number; // minutes
  compatibility_score: number; // 0-1
}

export interface OCRExtractedField {
  field_name: string;
  value: string;
  confidence: number; // 0-1
  bounding_box?: number[]; // [x, y, width, height]
}

export interface OCRResult {
  document_id: string;
  extracted_text: string;
  confidence_score: number; // 0-1
  identified_fields: OCRExtractedField[];
  processing_timestamp: string; // ISO datetime string
}

export interface OCRConfirmationRequest {
  document_id: string;
  confirmed_fields: Record<string, any>;
  rejected_fields: string[];
}

export interface OCRProcessingStatus {
  document_id: string;
  status: string; // pending, completed, failed
  progress: number; // 0-1
  error_message?: string;
}

export interface APIResponse<T> {
  data: T;
  success: boolean;
  message?: string;
}

export interface ErrorResponse {
  success: false;
  error: string;
  error_code?: string;
  details?: any;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
  version: string;
}