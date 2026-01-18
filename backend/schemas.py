from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, StrictBool, StrictInt, StrictStr


class CheckRequest(BaseModel):
    symptoms_text: StrictStr = Field("", description="Free-text description of symptoms")
    symptoms_tags: List[StrictStr] = Field(default_factory=list, description="Tag list for symptoms")
    leave_days: StrictInt = Field(..., ge=0)
    doctor_visited: StrictBool
    has_certificate: StrictBool
    has_lab_report: StrictBool
    has_doctor_documented_symptoms: StrictBool
    illness_start_date: date
    return_date: date
    planned_submission_date: date

    class Config:
        extra = "forbid"


class ChecklistItem(BaseModel):
    item: StrictStr
    required: StrictBool
    status: StrictStr
    hint: Optional[StrictStr] = None

    class Config:
        extra = "forbid"


class Deadline(BaseModel):
    last_submission_date: date
    status: StrictStr

    class Config:
        extra = "forbid"


class Citation(BaseModel):
    page: StrictInt
    snippet: StrictStr

    class Config:
        extra = "forbid"


class CheckResponse(BaseModel):
    score: StrictInt
    verdict: StrictStr
    reasons: List[StrictStr]
    checklist: List[ChecklistItem]
    deadline: Deadline
    next_steps: List[StrictStr]
    mentor_message: StrictStr
    citations: List[Citation]
    demo_mode: StrictBool = Field(False, description="True if running without real policy PDF")

    class Config:
        extra = "forbid"
