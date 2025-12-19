import React, { useState, useEffect } from 'react';
import './App.css';

interface TimeSlot {
  day: string;
  start_time: string;
  end_time: string;
  type: string;
}

interface DebugInfo {
  ocrData?: any;
  confirmedData?: any;
  timeblock?: any;
  confirmationMessage?: string;
}

function App() {
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [scheduleType, setScheduleType] = useState<'obligatory' | 'free_time'>('obligatory');
  const [freeTimeSlots, setFreeTimeSlots] = useState<TimeSlot[]>([]);
  const [uploading, setUploading] = useState(false);
  const [debugInfo, setDebugInfo] = useState<DebugInfo>({});

  const generateTimetableRows = (structuredData: any) => {
    if (!structuredData || Object.keys(structuredData).length === 0) {
      return [];
    }
    
    // Extract all unique time slots from the structured data
    const allTimeSlots = new Set<string>();
    const days = Object.keys(structuredData);
    
    // Collect all time slots from all days
    days.forEach(day => {
      const events = structuredData[day] || [];
      events.forEach((event: any) => {
        if (event.time_slot) {
          allTimeSlots.add(event.time_slot);
        }
      });
    });
    
    // Sort time slots chronologically
    const timeSlots = Array.from(allTimeSlots).sort((a, b) => {
      const timeA = a.split(' - ')[0];
      const timeB = b.split(' - ')[0];
      return timeA.localeCompare(timeB);
    });
    
    return timeSlots.map(timeSlot => (
      <tr key={timeSlot}>
        <td className="time-cell">{timeSlot}</td>
        {days.map(day => {
          const dayEvents = structuredData[day] || [];
          const event = dayEvents.find((e: any) => e.time_slot === timeSlot);
          
          return (
            <td key={day} className={event ? 'event-cell' : 'empty-cell'}>
              {event ? (
                <div className="event-content">
                  <div className="course-code">{event.course_code}</div>
                  <div className="course-details">{event.section}</div>
                  <div className="location">{event.location}</div>
                </div>
              ) : ''}
            </td>
          );
        })}
      </tr>
    ));
  };

  useEffect(() => {
    fetch('/health')
      .then(res => res.json())
      .then(data => setHealth(data))
      .catch(err => setError(err.message));
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
      setError(null);
    }
  };

  const convertTimeToISO = (timeStr: string, day: string): string => {
    // Handle null/undefined values
    if (!timeStr || !day) {
      const now = new Date();
      return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}T09:00:00`;
    }
    
    // Convert "9:00 AM" and "Monday" to ISO format (naive datetime)
    const today = new Date();
    const daysOfWeek = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    const targetDay = daysOfWeek.indexOf(day);
    const currentDay = today.getDay();
    
    // Calculate days until target day
    let daysUntil = targetDay - currentDay;
    if (daysUntil < 0) daysUntil += 7;
    
    const targetDate = new Date(today);
    targetDate.setDate(today.getDate() + daysUntil);
    
    // Parse time - handle different formats
    let hours = 9, minutes = 0;
    try {
      if (timeStr.includes(' ')) {
        const [time, period] = timeStr.split(' ');
        [hours, minutes] = time.split(':').map(Number);
        
        if (period === 'PM' && hours !== 12) hours += 12;
        if (period === 'AM' && hours === 12) hours = 0;
      } else {
        // Handle 24-hour format like "14:30"
        [hours, minutes] = timeStr.split(':').map(Number);
      }
    } catch (e) {
      console.warn('Time parsing failed:', timeStr, e);
    }
    
    targetDate.setHours(hours, minutes, 0, 0);
    
    // Return naive datetime format (without timezone)
    const year = targetDate.getFullYear();
    const month = String(targetDate.getMonth() + 1).padStart(2, '0');
    const date = String(targetDate.getDate()).padStart(2, '0');
    const hour = String(targetDate.getHours()).padStart(2, '0');
    const minute = String(targetDate.getMinutes()).padStart(2, '0');
    
    return `${year}-${month}-${date}T${hour}:${minute}:00`;
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file first');
      return;
    }

    setUploading(true);
    setError(null);
    setFreeTimeSlots([]);
    setDebugInfo({});

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('event_type', scheduleType === 'obligatory' ? 'obligation' : 'free_activity');

    try {
      // Step 1: Upload and OCR
      const ocrResponse = await fetch('/ocr/upload', {
        method: 'POST',
        body: formData,
      });

      if (!ocrResponse.ok) {
        const errorData = await ocrResponse.json();
        throw new Error(errorData.detail || 'OCR extraction failed');
      }

      const ocrData = await ocrResponse.json();
      const extracted = ocrData.data.extracted_data;
      
      // Store OCR data for debugging
      setDebugInfo(prev => ({ ...prev, ocrData: ocrData.data }));
      
      // Convert times to ISO format
      const confirmedFields = {
        ...extracted,
        start_time: convertTimeToISO(extracted.start_time, extracted.day),
        end_time: convertTimeToISO(extracted.end_time, extracted.day),
      };
      
      // Store confirmed data for debugging
      setDebugInfo(prev => ({ ...prev, confirmedData: confirmedFields }));
      
      // Step 2: Confirm OCR result - use timetable endpoint if structured data available
      const hasStructuredData = ocrData.data.structured_data && Object.keys(ocrData.data.structured_data).length > 0;
      const confirmEndpoint = hasStructuredData ? '/ocr/confirm-timetable' : '/ocr/confirm';
      
      const confirmResponse = await fetch(confirmEndpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          document_id: ocrData.data.document_id,
          confirmed_fields: confirmedFields,
        }),
      });

      if (!confirmResponse.ok) {
        const errorData = await confirmResponse.json();
        throw new Error(errorData.detail || 'Failed to confirm schedule');
      }

      const confirmData = await confirmResponse.json();
      setDebugInfo(prev => ({ 
        ...prev, 
        timeblock: confirmData.timeblock || confirmData.timeblocks,
        confirmationMessage: confirmData.message
      }));

      // Step 3: Get free time slots
      const freeTimeResponse = await fetch('/timetable/free-time');
      if (!freeTimeResponse.ok) {
        throw new Error('Failed to get free time');
      }

      const freeTimeData = await freeTimeResponse.json();
      setFreeTimeSlots(freeTimeData || []);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🐝 FreeBee</h1>
        <p>Find Your Free Time</p>
      </header>

      <main className="App-main">
        <div className="status-card">
          <h2>Backend Status</h2>
          {health ? (
            <div className="success">
              <p>✅ Backend is running ({health.service_mode} mode)</p>
            </div>
          ) : (
            <p className="error">❌ Backend not running</p>
          )}
        </div>

        <div className="upload-card">
          <h2>Upload Schedule</h2>
          <div className="upload-section">
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              disabled={uploading}
            />
            {selectedFile && <p className="file-name">📄 {selectedFile.name}</p>}
          </div>

          <div className="schedule-type">
            <label>
              <input
                type="radio"
                value="obligatory"
                checked={scheduleType === 'obligatory'}
                onChange={(e) => setScheduleType(e.target.value as 'obligatory')}
                disabled={uploading}
              />
              Obligatory Schedule
            </label>
            <label>
              <input
                type="radio"
                value="free_time"
                checked={scheduleType === 'free_time'}
                onChange={(e) => setScheduleType(e.target.value as 'free_time')}
                disabled={uploading}
              />
              Free Time Schedule
            </label>
          </div>

          <button
            onClick={handleUpload}
            disabled={!selectedFile || uploading}
            className="upload-btn"
          >
            {uploading ? 'Processing...' : 'Upload & Process'}
          </button>

          {error && <p className="error">❌ {error}</p>}
        </div>

        {debugInfo.ocrData && (
          <div className="debug-card">
            <h2>🔍 Step 1: OCR Extraction</h2>
            <div className="ocr-visual">
              <h3>Visual Layout (Bounding Boxes)</h3>
              <div className="ocr-canvas">
                {debugInfo.ocrData.identified_fields?.map((field: any, index: number) => (
                  <div
                    key={index}
                    className="ocr-box"
                    style={{
                      position: 'absolute',
                      left: `${field.bounding_box[0] / 8}px`,
                      top: `${field.bounding_box[1] / 4}px`,
                      width: `${field.bounding_box[2] / 8}px`,
                      height: `${field.bounding_box[3] / 4}px`,
                      border: '1px solid #3b82f6',
                      backgroundColor: 'rgba(59, 130, 246, 0.1)',
                      fontSize: '10px',
                      padding: '2px',
                      overflow: 'hidden',
                      whiteSpace: 'nowrap'
                    }}
                    title={`${field.value} (confidence: ${field.confidence.toFixed(2)})`}
                  >
                    {field.value}
                  </div>
                ))}
              </div>
            </div>
            <details>
              <summary>Raw OCR Data</summary>
              <pre>{JSON.stringify(debugInfo.ocrData, null, 2)}</pre>
            </details>
          </div>
        )}

        {debugInfo.confirmedData && (
          <div className="debug-card">
            <h2>🔄 Step 2: Converted Data</h2>
            <pre>{JSON.stringify(debugInfo.confirmedData, null, 2)}</pre>
          </div>
        )}

        {debugInfo.timeblock && (
          <div className="debug-card">
            <h2>✅ Step 3: Created TimeBlock(s)</h2>
            {debugInfo.confirmationMessage && (
              <p className="success-message">{debugInfo.confirmationMessage}</p>
            )}
            <pre>{JSON.stringify(debugInfo.timeblock, null, 2)}</pre>
          </div>
        )}

        {debugInfo.ocrData?.structured_data && (
          <div className="debug-card">
            <h2>📊 Step 3.5: Reconstructed Timetable</h2>
            <div className="timetable-grid">
              <table className="timetable-table">
                <thead>
                  <tr>
                    <th>Time</th>
                    {Object.keys(debugInfo.ocrData.structured_data).map(day => (
                      <th key={day}>{day.charAt(0).toUpperCase() + day.slice(1)}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {generateTimetableRows(debugInfo.ocrData.structured_data)}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {freeTimeSlots.length > 0 && (
          <div className="results-card">
            <h2>🆓 Step 4: Your Free Time Slots</h2>
            <div className="time-slots">
              {freeTimeSlots.map((slot, index) => (
                <div key={index} className="time-slot">
                  <span className="day">{slot.day}</span>
                  <span className="time">{slot.start_time} - {slot.end_time}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
