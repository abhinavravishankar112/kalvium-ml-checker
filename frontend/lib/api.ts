import { CheckRequest, CheckResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

async function fetchJson<T>(url: string, options: RequestInit): Promise<T> {
  try {
    const res = await fetch(url, options);
    if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `Request failed with status ${res.status}`);
    }
    return res.json();
  } catch (err: any) {
    throw new Error(err?.message || "Network error contacting backend");
  }
}

export async function checkLeave(payload: CheckRequest): Promise<CheckResponse> {
  return fetchJson<CheckResponse>(`${API_BASE}/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
