import { StatTile } from "@/components/ui/stat-tile";
import { formatUsd } from "@/lib/format";
import type { CostReport } from "@/lib/types";

/** LLM spend for the last week: today, the total, and how many calls the cache saved. */
export function CostWidget({ report }: { report: CostReport }) {
  const top = Math.max(...report.days.map((d) => d.cost_usd), 0);
  const saved = report.total_cached_calls;

  return (
    <div className="space-y-4">
      <dl className="grid gap-3 sm:grid-cols-3">
        <StatTile label="Today" value={formatUsd(report.today_cost_usd)} />
        <StatTile label={`Last ${report.days.length} days`} value={formatUsd(report.total_cost_usd)} />
        <StatTile
          label="LLM calls"
          value={String(report.total_calls)}
          hint={`${saved} answered from cache`}
        />
      </dl>
      {top > 0 && (
        <ul className="flex items-end gap-2" aria-label="LLM cost per day">
          {report.days.map((d) => (
            <li
              key={d.day}
              aria-label={`${d.day}: ${formatUsd(d.cost_usd)}`}
              className="flex h-24 flex-1 flex-col justify-end border-b border-slate-300"
            >
              <div
                data-testid="cost-column"
                className="w-full rounded-t bg-chart"
                style={{ height: `${(d.cost_usd / top) * 100}%` }}
              />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
