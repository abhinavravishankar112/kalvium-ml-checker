// README (frontend):
// HOW TO RUN:
// 1) npm install
// 2) npm run dev
// Set NEXT_PUBLIC_BACKEND_URL if backend runs on a different host.

"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { checkLeave } from "../lib/api";
import { CheckRequest } from "../lib/types";

const getTodayDate = () => {
  const today = new Date();
  return today.toISOString().split('T')[0];
};

const defaultForm: CheckRequest = {
  symptoms_text: "",
  symptoms_tags: [],
  leave_days: 1,
  doctor_visited: false,
  has_certificate: false,
  has_lab_report: false,
  has_doctor_documented_symptoms: false,
  illness_start_date: "",
  return_date: "",
  planned_submission_date: getTodayDate(),
};

export default function Home() {
  const [form, setForm] = useState<CheckRequest>(defaultForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  // Auto-calculate leave days when dates change
  useEffect(() => {
    if (form.illness_start_date && form.return_date) {
      const start = new Date(form.illness_start_date);
      const end = new Date(form.return_date);
      const diffTime = Math.abs(end.getTime() - start.getTime());
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      if (diffDays > 0 && diffDays !== form.leave_days) {
        setForm((prev) => ({ ...prev, leave_days: diffDays }));
      }
    }
  }, [form.illness_start_date, form.return_date, form.leave_days]);

  const handleChange = (key: keyof CheckRequest, value: string | boolean | number | string[]) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      // Extract tags from symptoms text (simple keyword extraction)
      const commonSymptoms = ['fever', 'cough', 'cold', 'headache', 'throat', 'pain', 'nausea', 'vomiting', 'diarrhea', 'fatigue'];
      const tags = commonSymptoms.filter(symptom => 
        form.symptoms_text.toLowerCase().includes(symptom)
      );
      
      const payload: CheckRequest = {
        ...form,
        symptoms_tags: tags.length > 0 ? tags : ['general'],
      };
      const res = await checkLeave(payload);
      sessionStorage.setItem("kalviumResult", JSON.stringify(res));
      router.push("/result");
    } catch (err: any) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="space-y-6">
      <div className="container-card flex items-center justify-between">
        <div>
          <p className="text-sm text-accent font-medium">Kalvium Medical Leave Checker</p>
          <h1 className="text-2xl font-semibold">Check eligibility in minutes</h1>
          <p className="text-slate-600 max-w-2xl text-sm">
            Enter the illness details, document statuses, and get a policy-aware score with required steps.
          </p>
        </div>
        <div className="hidden md:flex items-center space-x-2 text-sm text-slate-500">
          <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
          <span>Policy-aware checker</span>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="container-card space-y-6">
        <div className="space-y-2">
          <label className="block text-sm font-medium">Describe your symptoms</label>
          <textarea
            required
            className="w-full rounded-lg border border-slate-200 p-3"
            rows={3}
            value={form.symptoms_text}
            onChange={(e) => handleChange("symptoms_text", e.target.value)}
            placeholder="E.g., High fever of 102°F, severe sore throat, body ache, doctor prescribed complete bed rest..."
          />
          <p className="text-xs text-slate-500">Be specific about symptoms, severity, and doctor's advice</p>
        </div>

        <div className="grid md:grid-cols-3 gap-4">
          <div className="space-y-2">
            <label className="block text-sm font-medium">Illness start date</label>
            <input
              type="date"
              required
              className="w-full rounded-lg border border-slate-200 p-3"
              value={form.illness_start_date}
              onChange={(e) => handleChange("illness_start_date", e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="block text-sm font-medium">Return date</label>
            <input
              type="date"
              required
              className="w-full rounded-lg border border-slate-200 p-3"
              value={form.return_date}
              onChange={(e) => handleChange("return_date", e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="block text-sm font-medium">Leave days</label>
            <input
              type="number"
              min={0}
              className="w-full rounded-lg border border-slate-200 p-3 bg-slate-50"
              value={form.leave_days}
              onChange={(e) => handleChange("leave_days", Number(e.target.value))}
              readOnly
              title="Auto-calculated from start and return dates"
            />
            <p className="text-xs text-slate-500">Auto-calculated from dates</p>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-3">
          {[
            { key: "doctor_visited", label: "Visited doctor" },
            { key: "has_certificate", label: "Have medical certificate" },
            { key: "has_lab_report", label: "Lab report available" },
            { key: "has_doctor_documented_symptoms", label: "Doctor documented symptoms" },
          ].map((field) => (
            <label key={field.key} className="flex items-center space-x-2 text-sm">
              <input
                type="checkbox"
                checked={Boolean((form as any)[field.key])}
                onChange={(e) => handleChange(field.key as keyof CheckRequest, e.target.checked)}
              />
              <span>{field.label}</span>
            </label>
          ))}
        </div>

        {error && <p className="text-sm text-rose-600">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className={[
            "px-4 py-3 rounded-lg bg-accent text-white font-medium hover:opacity-90",
            "disabled:opacity-60 inline-flex items-center gap-2",
          ].join(" ")}
        >
          {loading && (
            <span className="h-3 w-3 rounded-full border-2 border-white/60 border-t-transparent animate-spin" />
          )}
          {loading ? "Checking..." : "Check leave"}
        </button>
      </form>
    </section>
  );
}
