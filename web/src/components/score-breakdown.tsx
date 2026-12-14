import { breakdownRows, type ScoreTone } from "@/lib/score";
import type { JobAnalysis } from "@/lib/types";

const BAR: Record<ScoreTone, string> = {
  great: "bg-emerald-500",
  good: "bg-lime-500",
  meh: "bg-amber-500",
  poor: "bg-red-500",
  unscored: "bg-slate-300",
};

export function ScoreBreakdown({ analysis }: { analysis: JobAnalysis | null }) {
  const rows = breakdownRows(analysis);
  if (rows.length === 0) {
    return <p className="text-sm text-slate-500">This job has not been analyzed yet.</p>;
  }
  return (
    <ul className="space-y-3">
      {rows.map((row) => (
        <li key={row.key}>
          <div className="flex justify-between text-sm">
            <span className="font-medium">{row.label}</span>
            <span>{row.score} / 10</span>
          </div>
          <div
            className="mt-1 h-2 rounded-full bg-slate-100"
            role="meter"
            aria-label={row.label}
            aria-valuemin={0}
            aria-valuemax={10}
            aria-valuenow={row.score}
          >
            <div
              className={`h-2 rounded-full ${BAR[row.tone]}`}
              style={{ width: `${Math.min(10, Math.max(0, row.score)) * 10}%` }}
            />
          </div>
          <p className="mt-1 text-xs text-slate-500">{row.reason}</p>
        </li>
      ))}
    </ul>
  );
}
