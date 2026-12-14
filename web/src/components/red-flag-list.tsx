import { Badge } from "@/components/ui/badge";
import type { RedFlagReport, Severity } from "@/lib/types";

const TONE: Record<Severity, "meh" | "poor"> = { low: "meh", medium: "meh", high: "poor" };
const ORDER: Record<Severity, number> = { high: 0, medium: 1, low: 2 };

export function RedFlagList({ report }: { report: RedFlagReport | null }) {
  if (!report) {
    return <p className="text-sm text-slate-500">Red flags have not been checked yet.</p>;
  }
  if (report.flags.length === 0) {
    return <p className="text-sm text-emerald-700">No red flags found.</p>;
  }
  const flags = [...report.flags].sort((a, b) => ORDER[a.severity] - ORDER[b.severity]);
  return (
    <ul className="space-y-3">
      {flags.map((flag) => (
        <li key={`${flag.code}-${flag.evidence}`} className="rounded-md border border-slate-200 p-3">
          <div className="flex items-center gap-2">
            <Badge tone={TONE[flag.severity]}>{flag.severity}</Badge>
            <span className="text-sm font-medium">{flag.reason}</span>
          </div>
          {flag.evidence && (
            <blockquote className="mt-2 border-l-2 border-slate-300 pl-3 text-xs text-slate-600">
              {flag.evidence}
            </blockquote>
          )}
        </li>
      ))}
    </ul>
  );
}
