from datetime import date, timedelta
from typing import Dict, List, Tuple

from schemas import CheckRequest, ChecklistItem, Deadline

MINOR_KEYWORDS = ["cold", "blocked nose", "mild fever", "headache"]
INFECTIOUS_KEYWORDS = ["flu", "viral", "infection", "contagious", "covid", "influenza"]


def _is_minor(symptoms_text: str) -> bool:
    text = symptoms_text.lower()
    return any(keyword in text for keyword in MINOR_KEYWORDS)


def _is_infectious(symptoms_text: str) -> bool:
    text = symptoms_text.lower()
    return any(keyword in text for keyword in INFECTIOUS_KEYWORDS)


def _deadline(return_date: date) -> Deadline:
    last_date = return_date + timedelta(days=3)
    return Deadline(last_submission_date=last_date, status="Pending")


def evaluate_request(payload: CheckRequest) -> Dict:
    score = 100
    reasons: List[str] = []

    if not payload.doctor_visited:
        score -= 40
        reasons.append("Doctor consultation missing.")

    if not payload.has_certificate:
        score -= 40
        reasons.append("Medical certificate not provided.")

    if _is_minor(payload.symptoms_text) and not payload.doctor_visited:
        score -= 25
        reasons.append("Symptoms look minor without doctor verification.")

    if _is_infectious(payload.symptoms_text) and not (
        payload.has_lab_report or payload.has_doctor_documented_symptoms
    ):
        score -= 15
        reasons.append("Infectious signs without lab report or doctor note.")

    if payload.planned_submission_date > payload.return_date + timedelta(days=3):
        score -= 50
        reasons.append("Submission planned beyond 3-day window after return.")

    if payload.has_certificate and payload.doctor_visited:
        score += 10

    score = max(0, min(score, 100))

    verdict = "Likely Approved" if score >= 80 else "Risky" if score >= 50 else "Likely Rejected"

    checklist = _build_checklist(payload)
    deadline = _build_deadline(payload.return_date, payload.planned_submission_date)
    next_steps = _next_steps(payload, deadline.status)

    return {
        "score": score,
        "verdict": verdict,
        "reasons": reasons if reasons else ["Meets most policy expectations."],
        "checklist": checklist,
        "deadline": deadline,
        "next_steps": next_steps,
    }


def _build_checklist(payload: CheckRequest) -> List[ChecklistItem]:
    items: List[ChecklistItem] = []

    items.append(
        ChecklistItem(
            item="Doctor visit proof",
            required=True,
            status="Done" if payload.doctor_visited else "Missing",
            hint="Include consultation summary or prescription.",
        )
    )
    items.append(
        ChecklistItem(
            item="Medical certificate",
            required=True,
            status="Done" if payload.has_certificate else "Missing",
            hint="Signed and dated certificate from treating doctor.",
        )
    )
    items.append(
        ChecklistItem(
            item="Lab report or documented symptoms",
            required=_is_infectious(payload.symptoms_text),
            status="Done"
            if (payload.has_lab_report or payload.has_doctor_documented_symptoms)
            else "Missing",
            hint="Attach lab results or doctor's noted symptoms if available.",
        )
    )
    items.append(
        ChecklistItem(
            item="Submission within 3 days of return",
            required=True,
            status="Planned"
            if payload.planned_submission_date <= payload.return_date + timedelta(days=3)
            else "Late",
            hint="Plan submission on or before the policy deadline.",
        )
    )
    return items


def _build_deadline(return_date: date, planned_submission_date: date) -> Deadline:
    last_date = return_date + timedelta(days=3)
    if planned_submission_date < last_date:
        status = "On Time"
    elif planned_submission_date == last_date:
        status = "Last Day"
    else:
        status = "Missed Deadline"
    return Deadline(last_submission_date=last_date, status=status)


def _next_steps(payload: CheckRequest, deadline_status: str) -> List[str]:
    steps: List[str] = []

    if not payload.has_certificate:
        steps.append("Obtain a signed medical certificate before submitting.")
    if not payload.doctor_visited:
        steps.append("Schedule a doctor consultation to validate symptoms.")
    if _is_infectious(payload.symptoms_text) and not (
        payload.has_lab_report or payload.has_doctor_documented_symptoms
    ):
        steps.append("Provide lab report or doctor's documented symptoms for infectious illnesses.")

    if deadline_status == "Missed Deadline":
        steps.append("Submit immediately and provide justification for the delay.")
    elif deadline_status == "Last Day":
        steps.append("Submit today to stay within the allowed window.")
    else:
        steps.append("Prepare documents now to submit within the 3-day window.")

    if not steps:
        steps.append("Proceed to submit with all required documents.")

    return steps
