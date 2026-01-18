"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { CheckResponse } from "../../lib/types";
import jsPDF from "jspdf";
import { ScoreCard } from "../../components/ScoreCard";
import { Reasons } from "../../components/Reasons";
import { Checklist } from "../../components/Checklist";
import { DeadlineTracker } from "../../components/DeadlineTracker";
import { NextSteps } from "../../components/NextSteps";
import { MentorMessage } from "../../components/MentorMessage";
import { Citations } from "../../components/Citations";

export default function ResultPage() {
  const [data, setData] = useState<CheckResponse | null>(null);
  const router = useRouter();

  const downloadReport = () => {
    if (!data) return;
    const doc = new jsPDF();
    const margin = 14;
    let y = 18;

    const addTitle = (text: string) => {
      doc.setFontSize(16);
      doc.text(text, margin, y);
      y += 8;
      doc.setFontSize(10);
      doc.text(`Date: ${new Date().toLocaleDateString()}`, margin, y);
      y += 10;
    };

    const addSection = (title: string, lines: string[]) => {
      doc.setFontSize(13);
      doc.text(title, margin, y);
      y += 6;
      doc.setFontSize(10);
      const wrapped = doc.splitTextToSize(lines.join("\n"), 180);
      wrapped.forEach((line) => {
        if (y > 280) {
          doc.addPage();
          y = 20;
        }
        doc.text(line, margin, y);
        y += 5;
      });
      y += 4;
    };

    addTitle("Kalvium Medical Leave Report");

    addSection("Summary", [
      `Score: ${data.score}/100`,
      `Verdict: ${data.verdict}`,
    ]);

    addSection("Reasons", data.reasons);

    const checklistLines = data.checklist.map(
      (c) => `${c.status === "Done" ? "[✓]" : "[ ]"} ${c.item} (${c.status})${c.hint ? ` - ${c.hint}` : ""}`
    );
    addSection("Checklist", checklistLines);

    addSection("Deadline", [
      `Last submission date: ${data.deadline.last_submission_date}`,
      `Status: ${data.deadline.status}`,
    ]);

    addSection("Next Steps", data.next_steps);

    addSection("Mentor Message", [data.mentor_message]);

    const citationLines = data.citations.length
      ? data.citations.map((c) => `Page ${c.page}: ${c.snippet}`)
      : ["No citations available."];
    addSection("Citations", citationLines);

    doc.save("kalvium-leave-report.pdf");
  };

  useEffect(() => {
    const raw = sessionStorage.getItem("kalviumResult");
    if (!raw) {
      router.push("/");
      return;
    }
    try {
      setData(JSON.parse(raw));
    } catch (err) {
      console.error("Failed to parse stored result", err);
      router.push("/");
    }
  }, [router]);

  if (!data) {
    return null;
  }

  return (
    <section className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <p className="text-sm text-slate-600">Kalvium Medical Leave Checker</p>
          <h1 className="text-3xl font-semibold">Your result</h1>
        </div>
        <div className="flex gap-2">
          <button
            onClick={downloadReport}
            className="px-3 py-2 rounded-lg border border-slate-200 bg-slate-900 text-white hover:opacity-90 text-sm"
          >
            Download Leave Report (PDF)
          </button>
          <button
            onClick={() => router.push("/")}
            className="px-3 py-2 rounded-lg border border-slate-200 hover:border-accent text-sm"
          >
            New check
          </button>
        </div>
      </div>

      {data.demo_mode && (
        <div className="bg-amber-50 border-l-4 border-amber-400 p-4 rounded-lg">
          <div className="flex items-start gap-3">
            <span className="text-2xl">⚠️</span>
            <div>
              <p className="font-semibold text-amber-900">Running in Demo Mode</p>
              <p className="text-sm text-amber-800 mt-1">
                Add policy PDF to <code className="bg-amber-100 px-1 rounded">backend/data/</code> to enable real citations.
              </p>
            </div>
          </div>
        </div>
      )}

      <ScoreCard score={data.score} verdict={data.verdict} />
      <Reasons reasons={data.reasons} />

      <div className="grid md:grid-cols-2 gap-4">
        <Checklist items={data.checklist} />
        <DeadlineTracker deadline={data.deadline} />
      </div>

      <NextSteps steps={data.next_steps} />
      <MentorMessage message={data.mentor_message} />
      <Citations citations={data.citations} />
    </section>
  );
}
