import { Citation } from "../lib/types";

interface Props {
  citations: Citation[];
}

export function Citations({ citations }: Props) {
  if (!citations.length) {
    return (
      <div className="container-card">
        <h3 className="text-lg font-semibold">Citations</h3>
        <p className="text-slate-600 text-sm mt-2">No policy citations available.</p>
      </div>
    );
  }

  return (
    <div className="container-card space-y-3">
      <h3 className="text-lg font-semibold">Citations</h3>
      {citations.map((c, idx) => (
        <div
          key={idx}
          className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-700"
        >
          <span className="font-semibold text-slate-800">Page {c.page}:</span> {c.snippet}
        </div>
      ))}
    </div>
  );
}
