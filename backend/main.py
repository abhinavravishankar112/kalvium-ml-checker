# README (backend):
# HOW TO RUN:
# 1) python -m venv venv && source venv/bin/activate
# 2) pip install -r requirements.txt
# 3) uvicorn main:app --reload --port 8000
# Optional: run ingest.py to rebuild the local Chroma index.
#
# SAMPLE CURL REQUEST:
# curl -X POST http://localhost:8000/check \
#   -H "Content-Type: application/json" \
#   -d '{
#     "symptoms_text": "High fever 101F, sore throat, prescribed bed rest by doctor",
#     "symptoms_tags": ["fever", "throat_pain", "viral"],
#     "leave_days": 4,
#     "doctor_visited": true,
#     "has_certificate": true,
#     "has_lab_report": false,
#     "has_doctor_documented_symptoms": true,
#     "illness_start_date": "2026-01-10",
#     "return_date": "2026-01-14",
#     "planned_submission_date": "2026-01-15"
#   }'
# Sample payload (curl):
# curl -X POST http://localhost:8000/check \
#   -H "Content-Type: application/json" \
#   -d '{
#     "symptoms_text": "High fever and sore throat, doctor advised rest",
#     "symptoms_tags": ["fever", "throat"],
#     "leave_days": 3,
#     "doctor_visited": true,
#     "has_certificate": true,
#     "has_lab_report": false,
#     "has_doctor_documented_symptoms": true,
#     "illness_start_date": "2026-01-10",
#     "return_date": "2026-01-13",
#     "planned_submission_date": "2026-01-14"
#   }'

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from rag import RAGHelper
from rules import evaluate_request
from schemas import CheckRequest, CheckResponse, Citation, Deadline

logger = logging.getLogger(__name__)

app = FastAPI(title="Kalvium Medical Leave Checker")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_helper = RAGHelper()


@app.on_event("startup")
def on_startup() -> None:
    rag_helper.index_policy()


@app.post("/check", response_model=CheckResponse)
def check_leave(payload: CheckRequest) -> CheckResponse:
    try:
        rule_result = evaluate_request(payload)

        query = _build_query(payload)
        retrieved = rag_helper.retrieve_clauses(query)
        rag_advice = rag_helper.generate_policy_advice(
            {
                "has_certificate": payload.has_certificate,
                "doctor_visited": payload.doctor_visited,
                "deadline_status": rule_result["deadline"].status,
            },
            retrieved,
        )

        merged_reasons = list(dict.fromkeys(rule_result["reasons"] + rag_advice["reasons"]))
        merged_next_steps = list(
            dict.fromkeys(rule_result.get("next_steps", []) + rag_advice.get("next_steps", []))
        )

        ordered_next_steps = [f"{idx + 1}. {step}" for idx, step in enumerate(merged_next_steps)]
     
        # Check if running in demo mode (no PDF available)
        demo_mode = not rag_helper.pdf_available
        if not retrieved:
            retrieved = rag_helper._demo_citations()
        
        citations = [Citation(page=snip.page, snippet=snip.snippet) for snip in retrieved]
     
        mentor_message = _mentor_message(
            payload,
            rule_result["verdict"],
            rule_result["score"],
            rule_result["deadline"].status,
        )
     
        return CheckResponse(
            score=rule_result["score"],
            verdict=rule_result["verdict"],
            reasons=merged_reasons,
            checklist=rule_result["checklist"],
            deadline=rule_result["deadline"],
            next_steps=ordered_next_steps,
            mentor_message=mentor_message,
            citations=citations,
            demo_mode=demo_mode,
        )
    except Exception as exc:
        logger.exception("Error in /check endpoint: %s", exc)
        # Fallback: return safe response with error message
        return CheckResponse(
            score=0,
            verdict="Likely Rejected",
            reasons=["Error processing request. Please try again or contact support."],
            checklist=[],
            deadline=Deadline(
                last_submission_date=payload.return_date,
                status="Error",
            ),
            next_steps=["Contact support for assistance."],
            mentor_message="An error occurred while processing your request. Please try again.",
            citations=[],
            demo_mode=True,
        )


def _build_query(payload: CheckRequest) -> str:
    tag_text = " ".join(payload.symptoms_tags)
    flags = [
        f"doctor_visited={payload.doctor_visited}",
        f"has_certificate={payload.has_certificate}",
        f"has_lab_report={payload.has_lab_report}",
        f"leave_days={payload.leave_days}",
    ]
    return f"Symptoms: {payload.symptoms_text} Tags: {tag_text} Flags: {' '.join(flags)}"


def _mentor_message(payload: CheckRequest, verdict: str, score: int, deadline_status: str) -> str:
    urgency = "Submit today if possible." if deadline_status != "On Time" else "You have time—submit within 3 days of your return date."
    
    summary_lines = [
        f"📋 Illness: {payload.illness_start_date} to {payload.return_date}",
        f"📝 Planning to submit: {payload.planned_submission_date}",
    ]
    
    if verdict == "Likely Approved":
        advice = [
            f"✅ Your request looks strong (Score: {score}/100)",
            "✓ All required documents appear to be in order",
            "✓ Keep copies of all documents ready for submission",
            f"• {urgency}"
        ]
    elif verdict == "Risky":
        advice = [
            f"⚠️ Your request is borderline (Score: {score}/100)",
            "• Your evidence is incomplete. Strengthen what you can:",
            "  - If you have a doctor's note, include it",
            "  - Add any lab reports or test results",
            "  - Write a brief explanation of your illness severity",
            "• Consider reaching out to your mentor to discuss",
            f"• {urgency}"
        ]
    else:  # Likely Rejected
        advice = [
            f"❌ Current details may not be sufficient (Score: {score}/100)",
            "• To improve your chances:",
            "  - Obtain a medical certificate from a registered doctor",
            "  - Get documented proof of symptoms (lab reports, prescriptions)",
            "  - Write a detailed explanation of your illness",
            "  - Contact your mentor to discuss your situation",
            "• Do not skip submission—submit with whatever proof you have",
            f"• {urgency}"
        ]
    
    return "\n".join(summary_lines + [""] + advice)
