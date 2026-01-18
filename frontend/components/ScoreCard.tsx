import { Verdict } from "../lib/types";

interface Props {
  score: number;
  verdict: Verdict;
}

const badgeColor: Record<Verdict, string> = {
  "Likely Approved": "bg-emerald-100 text-emerald-700 border-emerald-200",
  Risky: "bg-amber-100 text-amber-700 border-amber-200",
  "Likely Rejected": "bg-rose-100 text-rose-700 border-rose-200",
};

export function ScoreCard({ score, verdict }: Props) {
  return (
    <div className="container-card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-slate-500">Eligibility score</p>
          <h2 className="text-4xl font-semibold">{score}/100</h2>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-semibold border inline-flex items-center gap-2 ${badgeColor[verdict]}`}>
          <span className="h-2 w-2 rounded-full bg-current inline-block" />
          {verdict}
        </span>
      </div>
      <div className="mt-4 h-2 bg-slate-100 rounded-full">
        <div
          className="h-full rounded-full bg-accent"
          style={{ width: `${Math.min(score, 100)}%` }}
        />
      </div>
    </div>
  );
}
