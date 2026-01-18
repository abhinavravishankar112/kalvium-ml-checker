interface Props {
  steps: string[];
}

export function NextSteps({ steps }: Props) {
  return (
    <div className="container-card">
      <h3 className="text-lg font-semibold mb-3">Next steps</h3>
      <ul className="space-y-2 list-disc list-inside text-slate-700">
        {steps.map((step, idx) => (
          <li key={`${step}-${idx}`}>{step}</li>
        ))}
      </ul>
    </div>
  );
}
