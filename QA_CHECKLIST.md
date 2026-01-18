# QA Checklist: kalvium-ml-checker

## Frontend (Next.js 14)

### Type Safety ✓
- [x] TypeScript types in `lib/types.ts` match backend schema exactly
- [x] `CheckResponse` includes `demo_mode: boolean`
- [x] All components have proper type annotations
- [x] Form handler properly typed with `CheckRequest`
- [x] jsPDF import and PDF generation typed

### Client Components ✓
- [x] All pages have `"use client"` directive
  - `app/page.tsx` (form page)
  - `app/result/page.tsx` (results display with sessionStorage)
  - `components/MentorMessage.tsx` (uses useState)
- [x] Presentation components (Checklist, Reasons, NextSteps, etc.) don't need "use client"

### sessionStorage Usage ✓
- [x] Set in `app/page.tsx` after API call succeeds
- [x] Retrieved in `app/result/page.tsx` useEffect
- [x] Proper null check and redirect to "/" if missing
- [x] Error handling for JSON parsing

### API Client (`lib/api.ts`) ✓
- [x] Robust fetch wrapper with error handling
- [x] Uses `NEXT_PUBLIC_BACKEND_URL` env var (defaults to http://localhost:8000)
- [x] Proper TypeScript generics for type-safe responses
- [x] Returns descriptive error messages

### Forms & Routing ✓
- [x] Form validation on required fields (date inputs)
- [x] Checkbox state properly bound with `Boolean()`
- [x] Form submit creates proper `CheckRequest` payload
- [x] Router navigation to `/result` after successful API call
- [x] Results page redirects to `/` if no stored data
- [x] "New check" button returns to home

### Styling ✓
- [x] Tailwind CSS properly configured
- [x] No broken className strings (fixed inline-flex wrapping)
- [x] Demo mode warning banner styled properly
- [x] Download button styled with proper contrast

### PDF Export ✓
- [x] jsPDF library added to dependencies
- [x] Download button triggers PDF generation
- [x] PDF includes title, date, score, reasons, checklist, deadline, next steps, mentor message, citations
- [x] Handles pagination if content exceeds single page
- [x] Checkmarks shown as [✓] in checklist

---

## Backend (FastAPI)

### Type Safety (Pydantic) ✓
- [x] `CheckRequest` model with strict types (StrictStr, StrictBool, StrictInt)
- [x] `extra = "forbid"` on all models to reject unknown fields
- [x] Date fields properly typed as `date` (not string)
- [x] All nested models include extra forbid config
- [x] Response models match frontend expectations exactly

### CORS Configuration ✓
- [x] Allow origins restricted to `http://localhost:3000`
- [x] Allows credentials, all methods, all headers

### API Endpoint (`/check`) ✓
- [x] Accepts POST with JSON body
- [x] Response model enforced: `CheckResponse`
- [x] Error handling wraps entire endpoint
  - Returns safe fallback response if exception occurs
  - Never crashes; always returns valid JSON
  - Logs errors for debugging
- [x] Returns `demo_mode` flag when PDF unavailable

### Scoring Logic (`rules.py`) ✓
- [x] Date comparisons use `date` type (timezone-neutral)
- [x] `return_date + timedelta(days=3)` correctly computes 3-day window
- [x] Deadline status logic correct:
  - `submission < last_date` → "On Time"
  - `submission == last_date` → "Last Day"
  - `submission > last_date` → "Missed Deadline"
- [x] Score capping: `max(0, min(score, 100))`
- [x] Verdict mapping:
  - score >= 80: "Likely Approved"
  - 50 <= score < 80: "Risky"
  - score < 50: "Likely Rejected"

### RAG System (`rag.py`) ✓
- [x] PDF indexing gracefully handles missing file
- [x] Sets `pdf_available` flag when indexing fails
- [x] `_demo_citations()` returns hardcoded placeholder citations
- [x] Keyword search fallback always works (no API keys required)
- [x] HuggingFace embeddings fallback to keyword retrieval if embeddings fail
- [x] Ollama LLM optional (logged as warning if unavailable)
- [x] No crashes if Chroma unavailable

### Demo Mode ✓
- [x] When PDF missing: demo citations appear
- [x] Demo citations marked with "[Demo citation]" prefix
- [x] `demo_mode` boolean returned in response
- [x] App still fully functional without real policy PDF

### Error Handling ✓
- [x] Pydantic validation errors caught (invalid date format, missing required fields)
- [x] RAG indexing errors logged but don't crash
- [x] Endpoint wrapped in try-except returning safe fallback
- [x] All responses are valid JSON matching schema

### Testing with curl ✓
- [x] Sample curl command in main.py comments
- [x] Includes realistic payload with all required fields
- [x] Dates in YYYY-MM-DD format

---

## Integration

### Request/Response Flow ✓
- [x] Frontend form → JSON payload with string dates
- [x] Pydantic parses string dates to `date` objects
- [x] Backend processing uses `date` type
- [x] Response serializes dates back to strings for JSON
- [x] Frontend receives JSON and parses back to types

### Session Persistence ✓
- [x] Results stored in sessionStorage (cleared on browser close)
- [x] Page refresh retrieves from sessionStorage
- [x] New form submit overwrites previous result
- [x] Navigation to /result without stored data redirects to /

### File Structure ✓
- [x] Backend: `/backend/main.py`, `rules.py`, `rag.py`, `schemas.py`, `ingest.py`
- [x] Frontend: `/frontend/app/{page.tsx, result/page.tsx, layout.tsx, globals.css}`
- [x] Components: All present and properly exported
- [x] Data folder: Policy PDF location ready

---

## Deployment Checklist

- [ ] `pip install -r requirements.txt` runs without errors
- [ ] `npm install` in frontend completes
- [ ] Backend: `uvicorn main:app --reload` starts on port 8000
- [ ] Frontend: `npm run dev` starts on port 3000
- [ ] Form submission works end-to-end
- [ ] PDF download generates valid file
- [ ] Demo mode shows when PDF missing
- [ ] Errors don't crash backend

---

## Known Issues & Resolutions

| Issue | Status | Resolution |
|-------|--------|-----------|
| Embedding API key required | ✓ Fixed | HuggingFace uses free public model; keyword search fallback always available |
| sessionStorage unsafe on server | ✓ Fixed | All storage/retrieval in client components with "use client" |
| Long classNames breaking lines | ✓ Fixed | Reformatted button className to multi-line string array |
| Date timezone issues | ✓ Fixed | Using `datetime.date` (no time component) for clean comparison |

---

Generated: 2026-01-14
