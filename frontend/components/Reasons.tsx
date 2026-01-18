interface Props {
  reasons: string[];
}

export function Reasons({ reasons }: Props) {
  return (
    <div className="container-card">
      <h3 className="text-lg font-semibold mb-3">Reasons</h3>
      <ul className="space-y-2 list-disc list-inside text-slate-700">
        {reasons.map((reason, idx) => (
          <li key={`${reason}-${idx}`}>{reason}</li>
        ))}
      </ul>
    </div>
  );
}
