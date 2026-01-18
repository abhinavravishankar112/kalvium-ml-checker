# Kalvium Medical Leave Checker

A full-stack web application that helps students check their medical leave eligibility against Kalvium policy using RAG (Retrieval-Augmented Generation) with local LLM support.

## Features

- **Policy-aware scoring**: Deterministic rule-based evaluation
- **RAG-powered citations**: Retrieves relevant policy sections using ChromaDB
- **Local LLM support**: Optional Ollama integration (llama3.1)
- **Demo mode**: Works without PDF with placeholder citations
- **Interactive UI**: Clean Next.js 14 interface with real-time feedback
- **Smart checklist**: Tracks required documents and deadlines
- **Mentor message generator**: Ready-to-send formatted messages

## Tech Stack

### Backend
- **FastAPI**: REST API
- **ChromaDB**: Vector database for persistent storage
- **LlamaIndex**: RAG framework
- **PyPDF**: PDF parsing
- **Ollama**: Optional local LLM (llama3.1)

### Frontend
- **Next.js 14**: App Router
- **TypeScript**: Type safety
- **TailwindCSS**: Styling

## Project Structure

```
kalvium-ml-checker/
├── backend/
│   ├── main.py              # FastAPI app & endpoints
│   ├── rules.py             # Deterministic scoring logic
│   ├── rag.py               # RAG helper with ChromaDB
│   ├── schemas.py           # Pydantic models
│   ├── ingest.py            # Manual PDF indexing utility
│   ├── requirements.txt     # Python dependencies
│   ├── data/
│   │   └── medical_leave_policy.pdf  # Policy document
│   └── chroma_db/           # Vector store (auto-generated)
│
└── frontend/
    ├── app/
    │   ├── page.tsx         # Main form
    │   ├── result/page.tsx  # Results display
    │   ├── layout.tsx       # Root layout
    │   └── globals.css      # Global styles
    ├── components/          # UI components
    ├── lib/
    │   ├── api.ts           # Backend API client
    │   └── types.ts         # TypeScript types
    └── package.json

```

## Setup & Installation

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add policy PDF (REQUIRED for real citations)
# Place your PDF at: backend/data/medical_leave_policy.pdf

# Run server
uvicorn main:app --reload --port 8000
```

**Optional**: Install [Ollama](https://ollama.ai/) and pull llama3.1 for LLM-enhanced advice:
```bash
ollama pull llama3.1
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Environment Variables

### Frontend

Create `.env.local` (optional):
```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## Demo Mode

If no policy PDF is found, the app runs in **demo mode**:
- ✅ All functionality works (scoring, checklist, deadline tracking)
- ⚠️ Citations show placeholder examples
- 🔔 Warning banner appears on results page

To exit demo mode, add your policy PDF to `backend/data/medical_leave_policy.pdf` and restart the backend.

## API Contract

### POST `/check`

**Request:**
```json
{
  "symptoms_text": "High fever, sore throat",
  "symptoms_tags": ["fever", "throat pain"],
  "leave_days": 3,
  "doctor_visited": true,
  "has_certificate": true,
  "has_lab_report": false,
  "has_doctor_documented_symptoms": true,
  "illness_start_date": "2026-01-10",
  "return_date": "2026-01-13",
  "planned_submission_date": "2026-01-14"
}
```

**Response:**
```json
{
  "score": 85,
  "verdict": "Likely Approved",
  "reasons": ["Meets most policy expectations."],
  "checklist": [...],
  "deadline": {
    "last_submission_date": "2026-01-16",
    "status": "On Time"
  },
  "next_steps": ["1. Prepare documents now to submit within the 3-day window."],
  "mentor_message": "Summary -> Symptoms: High fever, sore throat...",
  "citations": [...],
  "demo_mode": false
}
```

## Scoring Rules

**Starting Score:** 100

**Deductions:**
- No doctor visit: -40
- No medical certificate: -40
- Minor symptoms without doctor: -25
- Infectious illness without lab/doc proof: -15
- Late submission (>3 days after return): -50

**Bonus:**
- Certificate + doctor visit: +10

**Verdict Mapping:**
- ≥80: Likely Approved
- 50-79: Risky
- <50: Likely Rejected

## Development

### Backend Manual Indexing

```bash
cd backend
python ingest.py
```

### Frontend Build

```bash
cd frontend
npm run build
npm start
```

## License

MIT

---

**Built for Kalvium students** 🎓
