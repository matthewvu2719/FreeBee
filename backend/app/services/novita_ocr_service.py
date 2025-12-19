import os
import uuid
import base64
import re
import cv2
from datetime import datetime
from typing import List, Dict, Tuple
from io import BytesIO
from PIL import Image
import numpy as np
from paddleocr import PaddleOCR
from app.models.ocr import OCRResult, OCRExtractedField

class NovitaOCRService:
    """Local PaddleOCR service with layout-aware extraction"""
    
    def __init__(self):
        # Initialize PaddleOCR
        self.ocr = PaddleOCR(
            use_angle_cls=True,  # Detect rotated text
            lang='en',
            use_gpu=False,
            show_log=False
        )
        self.processing_results = {}
    
    async def extract_text(self, file_data: bytes, filename: str) -> OCRResult:
        """Detect whether file is PDF or image"""
        if filename.lower().endswith('.pdf'):
            return await self.process_pdf(file_data, filename)
        else:
            return await self.process_image(file_data, filename)
    
    async def process_image(self, image_data: bytes, filename: str) -> OCRResult:
        """Process image with PaddleOCR and preserve layout"""
        document_id = str(uuid.uuid4())
        
        try:
            # Convert bytes to PIL Image
            image = Image.open(BytesIO(image_data))
            image_np = np.array(image)
            
            # Run PaddleOCR
            result = self.ocr.ocr(image_np, cls=True)
            
            # Extract text blocks with positions
            text_blocks = []
            all_text_lines = []
            
            if result and result[0]:
                for line in result[0]:
                    bbox = line[0]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                    text = line[1][0]  # recognized text
                    confidence = line[1][1]  # confidence score
                    
                    # Calculate bounding box [x, y, width, height]
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    x = int(min(x_coords))
                    y = int(min(y_coords))
                    width = int(max(x_coords) - min(x_coords))
                    height = int(max(y_coords) - min(y_coords))
                    
                    text_blocks.append({
                        'text': text,
                        'bbox': [x, y, width, height],
                        'confidence': confidence,
                        'top': y,
                        'left': x
                    })
            
            # Simple top-to-bottom, left-to-right ordering for raw text
            text_blocks_sorted = sorted(
                text_blocks,
                key=lambda b: (b["top"], b["left"])
            )
            
            # Reconstruct text preserving table layout
            reconstructed_text = "\n".join(b["text"] for b in text_blocks_sorted)
            
            # Parse into structured timetable (pass image for OpenCV grid detection)
            structured_timetable = self._parse_timetable_from_blocks(text_blocks_sorted, image_np)
            
            # Create OCRExtractedField objects + extract key fields for compatibility
            fields = []
            extracted_title = None
            extracted_day = None
            extracted_start_time = None
            extracted_end_time = None
            extracted_location = None
            
            # Add all text blocks
            for block in text_blocks_sorted:
                fields.append(OCRExtractedField(
                    field_name="text_block",
                    value=block['text'],
                    confidence=block['confidence'],
                    bounding_box=block['bbox']
                ))
            
            # Extract key fields from structured timetable for compatibility
            if structured_timetable:
                # Get first event from any day as sample
                for day, events in structured_timetable.items():
                    if events:
                        first_event = events[0]
                        extracted_title = first_event.get('course_name', 'Sample Course')
                        extracted_day = day.title()
                        extracted_start_time = first_event.get('start_time', '9:00')
                        extracted_end_time = first_event.get('end_time', '10:00')
                        extracted_location = first_event.get('location', '')
                        break
            
            # Guarantee non-null fallback values (force strings)
            extracted_title = str(extracted_title or "Timetable Event").strip() or "Timetable Event"
            extracted_day = str(extracted_day or "Monday").strip() or "Monday"
            extracted_start_time = str(extracted_start_time or "9:00").strip() or "9:00"
            extracted_end_time = str(extracted_end_time or "10:00").strip() or "10:00"
            extracted_location = str(extracted_location or "TBD").strip() or "TBD"
            
            # Add compatibility fields (all guaranteed non-null)
            fields.append(OCRExtractedField(field_name="title", value=extracted_title, confidence=0.9, bounding_box=[0,0,100,20]))
            fields.append(OCRExtractedField(field_name="day", value=extracted_day, confidence=0.9, bounding_box=[0,0,100,20]))
            fields.append(OCRExtractedField(field_name="start_time", value=extracted_start_time, confidence=0.9, bounding_box=[0,0,100,20]))
            fields.append(OCRExtractedField(field_name="end_time", value=extracted_end_time, confidence=0.9, bounding_box=[0,0,100,20]))
            fields.append(OCRExtractedField(field_name="location", value=extracted_location, confidence=0.9, bounding_box=[0,0,100,20]))
            
            # Calculate average confidence
            avg_confidence = sum(b['confidence'] for b in text_blocks) / len(text_blocks) if text_blocks else 0.0
            
            result = OCRResult(
                document_id=document_id,
                extracted_text=reconstructed_text,
                confidence_score=avg_confidence,
                identified_fields=fields,
                processing_timestamp=datetime.now()
            )
            result.structured_data = structured_timetable
            self.processing_results[document_id] = result
            return result
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            result = OCRResult(
                document_id=document_id,
                extracted_text=f"Error processing image: {str(e)}",
                confidence_score=0.0,
                identified_fields=[],
                processing_timestamp=datetime.now()
            )
            self.processing_results[document_id] = result
            return result
    
    async def process_pdf(self, pdf_data: bytes, filename: str) -> OCRResult:
        """Convert PDF pages to images and process each page"""
        document_id = str(uuid.uuid4())
        
        try:
            from pdf2image import convert_from_bytes
            
            pages = convert_from_bytes(pdf_data)
            all_texts = []
            all_fields = []
            combined_timetable: Dict[str, List[Dict]] = {}
            
            for page in pages:
                buffer = BytesIO()
                page.save(buffer, format='JPEG')
                page_bytes = buffer.getvalue()
                
                page_result = await self.process_image(page_bytes, filename)
                all_texts.append(page_result.extracted_text)
                all_fields.extend(page_result.identified_fields)
                
                # Merge structured timetable
                if hasattr(page_result, 'structured_data') and page_result.structured_data:
                    for day, events in page_result.structured_data.items():
                        combined_timetable.setdefault(day, []).extend(events)
            
            avg_confidence = sum(f.confidence for f in all_fields) / len(all_fields) if all_fields else 0.0
            
            result = OCRResult(
                document_id=document_id,
                extracted_text="\n\n".join(all_texts),
                confidence_score=avg_confidence,
                identified_fields=all_fields,
                processing_timestamp=datetime.now()
            )
            result.structured_data = combined_timetable
            self.processing_results[document_id] = result
            return result
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            result = OCRResult(
                document_id=document_id,
                extracted_text=f"Error processing PDF: {str(e)}",
                confidence_score=0.0,
                identified_fields=[],
                processing_timestamp=datetime.now()
            )
            self.processing_results[document_id] = result
            return result
    
    def _parse_timetable_from_blocks(self, blocks: List[Dict], image_np: np.ndarray) -> Dict[str, List[Dict]]:
        """
        FreeBee Timetable Pipeline (Steps 1-6)
        Production-ready timetable reconstruction
        """
        if not blocks:
            return {}
        
        print("� Starrting FreeBee-Grade Pipeline...")
        print(f"📍 Processing {len(blocks)} OCR blocks")
        
        # Use the complete FreeBee pipeline with OpenCV grid detection
        events = self._freebee_pipeline(blocks, image_np)
        
        # Convert events to our timetable format
        timetable = self._events_to_timetable(events)
        
        print(f"📊 Extracted {len(events)} events across {len(timetable)} days")
        return timetable
    
    def _freebee_pipeline(self, blocks: List[Dict], image_np: np.ndarray) -> List[Dict]:
        """FreeBee Timetable Pipeline with OpenCV Grid Detection"""
        
        print("🔍 Step 1: Detecting grid lines with OpenCV...")
        horizontal, vertical = self._detect_grid_lines(image_np)
        
        print("🔍 Step 2: Extracting grid cell rectangles...")
        cells = self._extract_grid_cells(horizontal, vertical)
        
        print("🔍 Step 3: Assigning OCR blocks to grid cells...")
        cells = self._assign_blocks_to_cells(blocks, cells)
        
        print("🔍 Step 4: Detecting row-spanning events...")
        expanded_events = self._expand_row_spans(cells)
        
        print("🔍 Step 5: Semantic layout detection...")
        days = self._detect_days_from_cells(cells)
        times = self._detect_times_from_cells(cells)
        
        print("🔍 Step 6: Event extraction...")
        events = self._extract_events_from_grid(expanded_events, days, times)
        
        print("🔍 Step 7: Post-OCR cleanup...")
        for event in events:
            event["raw_text"] = self._cleanup_event_text(event["raw_text"])
        
        return events
    
    def _detect_grid_lines(self, image_np: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Detect grid lines using OpenCV (the real Image2Cal approach)"""
        
        gray = cv2.cvtColor(image_np, cv2.COLOR_BGR2GRAY)
        
        # Binary image
        bw = cv2.adaptiveThreshold(~gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, -2)
        
        # Detect horizontal lines
        horizontal = bw.copy()
        h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
        horizontal = cv2.erode(horizontal, h_kernel)
        horizontal = cv2.dilate(horizontal, h_kernel)
        
        # Detect vertical lines
        vertical = bw.copy()
        v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
        vertical = cv2.erode(vertical, v_kernel)
        vertical = cv2.dilate(vertical, v_kernel)
        
        print(f"📏 Detected grid lines using OpenCV")
        return horizontal, vertical
    
    def _extract_grid_cells(self, horizontal: np.ndarray, vertical: np.ndarray) -> List[Dict]:
        """Extract exact grid intersections and build cell rectangles"""
        
        intersections = cv2.bitwise_and(horizontal, vertical)
        points = cv2.findNonZero(intersections)
        
        if points is None:
            print("⚠️ No grid intersections found")
            return []
        
        points = sorted(points, key=lambda p: (p[0][1], p[0][0]))
        
        # Cluster points into rows
        rows = []
        row = []
        tol = 10
        
        for p in points:
            if not row or abs(p[0][1] - row[-1][0][1]) <= tol:
                row.append(p)
            else:
                rows.append(row)
                row = [p]
        if row:
            rows.append(row)
        
        # Build cell rectangles
        cells = []
        for r in range(len(rows) - 1):
            for c in range(len(rows[r]) - 1):
                if c < len(rows[r+1]):
                    x1, y1 = rows[r][c][0]
                    x2, y2 = rows[r+1][c+1][0] if c+1 < len(rows[r+1]) else (x1 + 100, y1 + 30)
                    
                    cells.append({
                        "row": r,
                        "col": c,
                        "bbox": (x1, y1, x2, y2),
                        "blocks": [],
                        "text": ""
                    })
        
        print(f"📊 Extracted {len(cells)} grid cells from intersections")
        return cells
    
    def _assign_blocks_to_cells(self, blocks: List[Dict], cells: List[Dict]) -> List[Dict]:
        """Assign OCR blocks to grid cells by center-point containment (Image2Cal approach)"""
        
        # Initialize all cells
        for cell in cells:
            cell["blocks"] = []
        
        assigned_blocks = set()
        
        # Pass 1: Center-point containment
        for b in blocks:
            bx, by, bw, bh = b["bbox"]
            # Use block center instead of intersection
            cx = bx + bw / 2
            cy = by + bh / 2
            
            for cell in cells:
                x1, y1, x2, y2 = cell["bbox"]
                if x1 <= cx <= x2 and y1 <= cy <= y2:
                    cell["blocks"].append(b)
                    assigned_blocks.add(id(b))
                    break
        
        # Pass 2: Fallback assignment to nearest cell (CRITICAL)
        unassigned_blocks = [b for b in blocks if id(b) not in assigned_blocks]
        print(f"🔄 Assigning {len(unassigned_blocks)} unassigned blocks to nearest cells")
        
        for b in unassigned_blocks:
            bx, by, bw, bh = b["bbox"]
            cx = bx + bw / 2
            cy = by + bh / 2
            
            # Find nearest cell by center distance
            nearest = min(cells, key=lambda c: 
                abs(c["bbox"][0] + (c["bbox"][2] - c["bbox"][0]) / 2 - cx) +
                abs(c["bbox"][1] + (c["bbox"][3] - c["bbox"][1]) / 2 - cy)
            )
            nearest["blocks"].append(b)
        
        # Merge text from all blocks in each cell
        for cell in cells:
            cell["text"] = " ".join(b["text"] for b in cell["blocks"])
        
        # Filter out empty cells
        non_empty_cells = [c for c in cells if c["text"].strip()]
        print(f"📊 Assigned blocks to {len(non_empty_cells)} non-empty cells")
        return cells
    
    def _expand_row_spans(self, cells: List[Dict]) -> List[Dict]:
        """Detect row-spanning events (THE FIX for multi-hour courses)"""
        
        expanded = []
        
        # Group cells by column
        cols = {}
        for cell in cells:
            col = cell["col"]
            if col not in cols:
                cols[col] = []
            cols[col].append(cell)
        
        # Sort each column by row
        for col in cols:
            cols[col].sort(key=lambda c: c["row"])
        
        # Detect spanning in each column
        for col, col_cells in cols.items():
            for i, cell in enumerate(col_cells):
                if not cell["text"].strip():
                    continue
                
                start_row = cell["row"]
                end_row = start_row
                
                # Extend while next cells in same column are empty
                j = i + 1
                while j < len(col_cells):
                    next_cell = col_cells[j]
                    if next_cell["row"] == end_row + 1 and not next_cell["text"].strip():
                        end_row += 1
                        j += 1
                    else:
                        break
                
                # Create expanded event
                expanded.append({
                    "row": start_row,
                    "end_row": end_row,
                    "col": col,
                    "raw_text": cell["text"],
                    "spans_rows": end_row - start_row + 1
                })
                
                if end_row > start_row:
                    print(f"📏 Found spanning event: '{cell['text'][:30]}...' spans rows {start_row}-{end_row}")
        
        return expanded
    
    def _normalize_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """Add centers, bottom, right, normalize noisy OCR boxes"""
        for b in blocks:
            x, y, w, h = b["bbox"]
            b["cx"] = x + w / 2
            b["cy"] = y + h / 2
            b["right"] = x + w
            b["bottom"] = y + h
        return blocks
    
    def _cluster_rows(self, blocks: List[Dict]) -> List[List[Dict]]:
        """Row clustering (improved, adaptive)"""
        blocks = sorted(blocks, key=lambda b: b["cy"])
        heights = [b["bbox"][3] for b in blocks]
        row_tol = min(40, max(12, int(np.median(heights) * 0.7)))
        
        print(f"📏 Adaptive row tolerance: {row_tol}px (capped at 40px)")
        
        rows = []
        current = []
        
        for b in blocks:
            if not current:
                current = [b]
            elif abs(b["cy"] - np.mean([x["cy"] for x in current])) <= row_tol:
                current.append(b)
            else:
                rows.append(current)
                current = [b]
        
        if current:
            rows.append(current)
        
        # Sort left-to-right inside rows
        for r in rows:
            r.sort(key=lambda b: b["cx"])
        
        print(f"📏 Detected {len(rows)} rows")
        return rows
    
    def _cluster_columns(self, blocks: List[Dict]) -> List[List[Dict]]:
        """Column clustering (center-based)"""
        blocks = sorted(blocks, key=lambda b: b["cx"])
        widths = [b["bbox"][2] for b in blocks]
        col_tol = min(80, max(20, int(np.median(widths) * 1.2)))
        
        print(f"📐 Adaptive column tolerance: {col_tol}px (capped at 80px)")
        
        columns = []
        current = []
        
        for b in blocks:
            if not current:
                current = [b]
            elif abs(b["cx"] - np.mean([x["cx"] for x in current])) <= col_tol:
                current.append(b)
            else:
                columns.append(current)
                current = [b]
        
        if current:
            columns.append(current)
        
        print(f"📐 Detected {len(columns)} columns")
        return columns
    
    def _assign_cells(self, rows: List[List[Dict]], columns: List[List[Dict]]) -> Dict:
        """Grid Cell Assignment (HARD REQUIREMENT)"""
        grid = {}
        
        for ri, row in enumerate(rows):
            for ci, col in enumerate(columns):
                grid[(ri, ci)] = []
        
        # Assign each block to closest row/column
        for b in sum(rows, []):
            ri = min(range(len(rows)), key=lambda i: abs(b["cy"] - np.mean([x["cy"] for x in rows[i]])))
            ci = min(range(len(columns)), key=lambda i: abs(b["cx"] - np.mean([x["cx"] for x in columns[i]])))
            grid[(ri, ci)].append(b)
        
        # Merge text inside each cell
        cells = {}
        for (ri, ci), blocks in grid.items():
            if not blocks:
                continue
            blocks.sort(key=lambda b: (b["cy"], b["cx"]))
            text = " ".join(b["text"] for b in blocks)
            cells[(ri, ci)] = {
                "row": ri,
                "col": ci,
                "text": text.strip(),
                "blocks": blocks
            }
        
        print(f"📊 Created {len(cells)} non-empty cells")
        return cells
    
    def _detect_days(self, cells: Dict) -> Dict[int, str]:
        """Detect day headers"""
        DAY_MAP = {
            "mon": "monday", "tue": "tuesday", "wed": "wednesday",
            "thu": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday"
        }
        
        # Debug: show what's in the first few rows
        print("🔍 Checking header rows for day names:")
        for r in range(min(3, max([row for row, col in cells.keys()]) + 1)):
            row_cells = [(c, cells.get((r, c), {}).get("text", "")) for c in range(6)]
            print(f"   Row {r}: {row_cells}")
        
        days = {}
        # Check first 3 rows for day headers (not just row 0)
        for (r, c), cell in cells.items():
            if r > 2:  # Check first 3 rows
                continue
            t = cell["text"].lower()
            for k, v in DAY_MAP.items():
                if k in t:
                    days[c] = v
                    print(f"📅 Column {c}: {v} (found in row {r})")
        
        return days
    
    def _detect_times(self, cells: Dict) -> Dict[int, str]:
        """Detect time rows with strong regex to avoid false positives"""
        
        # Debug: show what's in the first column
        print("🔍 Checking first column for time patterns:")
        for r in range(min(10, max([row for row, col in cells.keys()]) + 1)):
            if (r, 0) in cells:
                text = cells[(r, 0)]["text"]
                print(f"   Row {r}, Col 0: '{text}'")
        
        # Very strict time patterns
        TIME_PATTERNS = [
            r"^\s*([01]?\d|2[0-3]):[0-5]\d\s*$",  # 9:00, 14:30
            r"^\s*([01]?\d|2[0-3]):[0-5]\d\s*-\s*([01]?\d|2[0-3]):[0-5]\d\s*$",  # 9:00-10:00
            r"^\s*([01]?\d|2[0-3]):[0-5]\d\s*([AP]M)?\s*$",  # 9:00 AM
        ]
        
        times = {}
        for (r, c), cell in cells.items():
            if c != 0:  # Only check first column
                continue
            
            text = cell["text"].strip()
            
            # Skip if contains course code patterns
            if re.search(r'[A-Z]{2,4}\d{3}', text):  # Skip APS111, CIV100, etc.
                continue
            
            # Check against time patterns
            for pattern in TIME_PATTERNS:
                if re.match(pattern, text, re.IGNORECASE):
                    times[r] = text
                    print(f"⏰ Row {r}: '{text}'")
                    break
        
        return times
    
    def _extract_events(self, cells: Dict, days: Dict[int, str], times: Dict[int, str]) -> List[Dict]:
        """Event Extraction (Grid → Timetable)"""
        events = []
        
        for (r, c), cell in cells.items():
            if r == 0 or c == 0:  # Skip headers
                continue
            if c not in days or r not in times:
                continue
            
            content = cell["text"]
            if not content or content in ["-", "—"]:
                continue
            
            events.append({
                "day": days[c],
                "time": times[r],
                "raw_text": content,
                "row": r,
                "col": c
            })
        
        return events
    
    def _cleanup_event_text(self, text: str) -> str:
        """Post-OCR Cleanup (HIGH IMPACT)"""
        fixes = {
            "lO": "10",
            "O0": "00", 
            "T ue": "Tue",
            "W ed": "Wed"
        }
        
        for k, v in fixes.items():
            text = text.replace(k, v)
        
        text = re.sub(r"\s+", " ", text)
        return text.strip()
    
    def _detect_days_from_cells(self, cells: List[Dict]) -> Dict[int, str]:
        """Detect day headers from grid cells with fallback"""
        DAY_MAP = {
            "mon": "monday", "tue": "tuesday", "wed": "wednesday",
            "thu": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday"
        }
        
        # Debug: show what's in the header rows
        print("🔍 Checking header cells for day names:")
        header_cells = [c for c in cells if c["row"] <= 2]
        for cell in header_cells:
            print(f"   Row {cell['row']}, Col {cell['col']}: '{cell['text']}'")
        
        days = {}
        for cell in header_cells:
            text = cell["text"].lower()
            for k, v in DAY_MAP.items():
                if k in text:
                    days[cell["col"]] = v
                    print(f"📅 Column {cell['col']}: {v}")
        
        # FALLBACK: If no days found in grid, scan all OCR blocks directly
        if len(days) == 0:
            print("⚠️ No days found in grid cells, trying fallback detection...")
            days = self._detect_days_fallback(cells)
        
        print(f"📅 Total days found: {len(days)}")
        return days
    
    def _detect_times_from_cells(self, cells: List[Dict]) -> Dict[int, str]:
        """Detect time rows from grid cells with fallback"""
        TIME_PATTERNS = [
            r"^\s*([01]?\d|2[0-3]):[0-5]\d\s*$",  # 9:00, 14:30
            r"^\s*([01]?\d|2[0-3]):[0-5]\d\s*-\s*([01]?\d|2[0-3]):[0-5]\d\s*$",  # 9:00-10:00
        ]
        
        # Debug: show what's in the first column
        print("🔍 Checking first column for time patterns:")
        time_cells = [c for c in cells if c["col"] == 0]
        for cell in time_cells[:10]:  # Show first 10
            print(f"   Row {cell['row']}, Col 0: '{cell['text']}'")
        
        times = {}
        for cell in time_cells:
            text = cell["text"].strip()
            
            # Skip if contains course code patterns
            if re.search(r'[A-Z]{2,4}\d{3}', text):
                continue
            
            # Check against time patterns
            for pattern in TIME_PATTERNS:
                if re.match(pattern, text, re.IGNORECASE):
                    times[cell["row"]] = text
                    print(f"⏰ Row {cell['row']}: '{text}'")
                    break
        
        # FALLBACK: If no times found in grid, scan all OCR blocks directly
        if len(times) == 0:
            print("⚠️ No times found in grid cells, trying fallback detection...")
            times = self._detect_times_fallback(cells)
        
        print(f"⏰ Total times found: {len(times)}")
        return times
    
    def _extract_events_from_grid(self, expanded_events: List[Dict], days: Dict[int, str], times: Dict[int, str]) -> List[Dict]:
        """Extract events from grid with day/time context"""
        events = []
        
        for event in expanded_events:
            # Skip empty cells
            if not event.get("raw_text", "").strip():
                continue
                
            col = event["col"]
            row = event["row"]
            
            if col not in days or row not in times:
                continue
            
            events.append({
                "day": days[col],
                "time": times[row],
                "raw_text": event["raw_text"],
                "row": row,
                "col": col,
                "spans_rows": event.get("spans_rows", 1)
            })
        
        return events
    
    def _detect_days_fallback(self, cells: List[Dict]) -> Dict[int, str]:
        """Fallback: Scan all OCR blocks directly for day names when grid detection fails"""
        DAY_MAP = {
            "mon": "monday", "tue": "tuesday", "wed": "wednesday", 
            "thu": "thursday", "fri": "friday", "sat": "saturday", "sun": "sunday"
        }
        
        print("🔄 Fallback day detection: scanning all OCR blocks...")
        
        # Collect all blocks from cells
        all_blocks = []
        for cell in cells:
            all_blocks.extend(cell.get("blocks", []))
        
        # Sort blocks by x-coordinate to detect column positions
        all_blocks.sort(key=lambda b: b["bbox"][0])
        
        days = {}
        for block in all_blocks:
            text = block["text"].lower().strip()
            
            # Check if this block contains a day name
            for short_day, full_day in DAY_MAP.items():
                if short_day in text or full_day in text:
                    # Estimate column based on x-position
                    x_pos = block["bbox"][0]
                    # Simple column estimation (divide image width into 7 columns)
                    estimated_col = min(6, max(0, int(x_pos / 100)))  # Rough estimate
                    
                    days[estimated_col] = full_day
                    print(f"📅 Fallback found: {full_day} at x={x_pos} → col {estimated_col}")
                    break
        
        return days
    
    def _detect_times_fallback(self, cells: List[Dict]) -> Dict[int, str]:
        """Fallback: Scan leftmost OCR blocks for time patterns when grid detection fails"""
        TIME_PATTERNS = [
            r"([01]?\d|2[0-3]):[0-5]\d",  # More flexible: 9:00, 14:30
            r"([01]?\d|2[0-3]):[0-5]\d\s*-\s*([01]?\d|2[0-3]):[0-5]\d",  # 9:00-10:00
        ]
        
        print("🔄 Fallback time detection: scanning leftmost OCR blocks...")
        
        # Collect all blocks from cells
        all_blocks = []
        for cell in cells:
            all_blocks.extend(cell.get("blocks", []))
        
        # Sort blocks by y-coordinate to detect row positions
        all_blocks.sort(key=lambda b: b["bbox"][1])
        
        # Find leftmost blocks (likely time column)
        leftmost_x = min(b["bbox"][0] for b in all_blocks) if all_blocks else 0
        leftmost_blocks = [b for b in all_blocks if b["bbox"][0] <= leftmost_x + 50]  # 50px tolerance
        
        times = {}
        for i, block in enumerate(leftmost_blocks):
            text = block["text"].strip()
            
            # Skip if contains course code patterns
            if re.search(r'[A-Z]{2,4}\d{3}', text):
                continue
            
            # Check against time patterns
            for pattern in TIME_PATTERNS:
                if re.search(pattern, text, re.IGNORECASE):
                    # Estimate row based on y-position
                    y_pos = block["bbox"][1]
                    estimated_row = min(20, max(0, int(y_pos / 30)))  # Rough estimate
                    
                    times[estimated_row] = text
                    print(f"⏰ Fallback found: '{text}' at y={y_pos} → row {estimated_row}")
                    break
        
        return times
    
    def _events_to_timetable(self, events: List[Dict]) -> Dict[str, List[Dict]]:
        """Convert events to our timetable format"""
        timetable = {}
        
        for event in events:
            day = event["day"]
            if day not in timetable:
                timetable[day] = []
            
            # Parse time range with normalization
            time_text = event["time"]
            start_time, end_time = self._normalize_time_range(time_text)
            
            # Parse course information
            course_info = self._parse_course_text(event["raw_text"])
            
            # Guarantee non-null course name (force string)
            course_name = course_info.get('course_name') or event.get("raw_text") or "Unknown Course"
            course_name = str(course_name).strip() or "Unknown Course"  # Force string and handle empty
            
            timetable_event = {
                'time_slot': time_text,
                'start_time': start_time.strip(),
                'end_time': end_time.strip(),
                'course_code': course_info.get('course_code', ''),
                'course_name': course_name,
                'location': course_info.get('location', ''),
                'section': course_info.get('section', ''),
                'raw_text': event["raw_text"]
            }
            
            timetable[day].append(timetable_event)
        
        # Sort events by time for each day
        for day in timetable:
            timetable[day] = sorted(timetable[day], key=lambda x: x['start_time'])
        
        return timetable
    
    def _normalize_time_range(self, time_text: str) -> tuple:
        """Normalize time range, ensuring end_time > start_time"""
        from datetime import datetime, timedelta
        
        try:
            if " - " in time_text:
                parts = time_text.split(" - ", 1)
                if len(parts) == 2:
                    start_time = datetime.strptime(parts[0].strip(), "%H:%M")
                    end_time = datetime.strptime(parts[1].strip(), "%H:%M")
                    
                    # Ensure end_time > start_time
                    if end_time <= start_time:
                        end_time = start_time + timedelta(hours=1)
                    
                    return start_time.strftime("%H:%M"), end_time.strftime("%H:%M")
            else:
                # Single time - default 1-hour block
                start_time = datetime.strptime(time_text.strip(), "%H:%M")
                end_time = start_time + timedelta(hours=1)
                return start_time.strftime("%H:%M"), end_time.strftime("%H:%M")
                
        except Exception as e:
            # Robust fallback
            print(f"⚠️ Time parsing failed for '{time_text}': {e}")
            start_time = datetime.strptime("09:00", "%H:%M")
            end_time = start_time + timedelta(hours=1)
            return start_time.strftime("%H:%M"), end_time.strftime("%H:%M")
    
    def _parse_course_text(self, text: str) -> Dict[str, str]:
        """Parse course text to extract structured information"""
        
        # Patterns for course information
        course_code_pattern = r'([A-Z]{2,4}\s+[A-Z]{2,4}\s+\d{4})'
        location_pattern = r'\[([^\]]+)\]'
        section_pattern = r'Section\s+([A-Z]\s+Term\s+[A-Z])'
        
        course_code = ''
        location = ''
        section = ''
        
        # Extract course code
        course_match = re.search(course_code_pattern, text)
        if course_match:
            course_code = course_match.group(1)
        
        # Extract location
        location_match = re.search(location_pattern, text)
        if location_match:
            location = location_match.group(1)
        
        # Extract section
        section_match = re.search(section_pattern, text)
        if section_match:
            section = section_match.group(1)
        
        return {
            'course_code': course_code,
            'course_name': course_code or text,  # Use course code as name, fallback to full text
            'location': location,
            'section': section
        }

    def get_processing_result(self, document_id: str) -> OCRResult:
        return self.processing_results.get(document_id)


# Global instance
novita_ocr_service = NovitaOCRService()
