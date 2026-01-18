import { ChecklistItem } from "../lib/types";

interface Props {
  items: ChecklistItem[];
}

export function Checklist({ items }: Props) {
  return (
    <div className="container-card">
      <h3 className="text-lg font-semibold mb-3">Checklist</h3>
      <div className="space-y-3">
        {items.map((item) => (
          <div key={item.item} className="flex justify-between items-start">
            <div className="flex items-start gap-2">
              <span className="text-lg leading-6">
                {item.status === "Done" ? "✅" : item.status === "Planned" ? "⚠️" : "⚠️"}
              </span>
              <div>
                <p className="font-medium">{item.item}</p>
              {item.hint && <p className="text-sm text-slate-500">{item.hint}</p>}
              </div>
            </div>
            <span
              className={`px-2 py-1 rounded text-sm border ${
                item.status === "Done"
                  ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                  : item.status === "Planned"
                  ? "bg-amber-50 text-amber-700 border-amber-200"
                  : "bg-rose-50 text-rose-700 border-rose-200"
              }`}
            >
              {item.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
