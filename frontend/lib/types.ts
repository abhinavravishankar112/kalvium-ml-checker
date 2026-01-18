export type Verdict = "Likely Approved" | "Risky" | "Likely Rejected";

export interface CheckRequest {
  symptoms_text: string;
  symptoms_tags: string[];
  leave_days: number;
  doctor_visited: boolean;
  has_certificate: boolean;
  has_lab_report: boolean;
  has_doctor_documented_symptoms: boolean;
  illness_start_date: string;
  return_date: string;
  planned_submission_date: string;
}

export interface ChecklistItem {
  item: string;
  required: boolean;
  status: string;
  hint?: string | null;
}

export interface Deadline {
  last_submission_date: string;
  status: string;
}

export interface Citation {
  page: number;
  snippet: string;
}

export interface CheckResponse {
  score: number;
  verdict: Verdict;
  reasons: string[];
  checklist: ChecklistItem[];
  deadline: Deadline;
  next_steps: string[];
  mentor_message: string;
  citations: Citation[];
  demo_mode: boolean;
}
