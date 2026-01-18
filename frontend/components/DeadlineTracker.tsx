import { Deadline } from "../lib/types";

interface Props {
  deadline: Deadline;
}

export function DeadlineTracker({ deadline }: Props) {
  return (
    <div className="container-card">
      <h3 className="text-lg font-semibold mb-2">Deadline</h3>
      <p className="text-sm text-slate-600">Last submission date</p>
      <p className="text-2xl font-semibold">{deadline.last_submission_date}</p>
      <p className="mt-2 inline-flex px-3 py-1 rounded-full text-sm bg-slate-100 text-slate-700">
        {deadline.status}
      </p>
    </div>
  );
}
