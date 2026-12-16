import { StatTile } from "@/components/ui/stat-tile";
import { formatPkr, formatRate } from "@/lib/format";
import type { AnalyticsReport } from "@/lib/types";

export function OutcomeTiles({ report }: { report: AnalyticsReport }) {
  const { outcomes, earnings } = report;
  return (
    <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <StatTile label="Proposals sent" value={String(outcomes.sent)} hint={`${outcomes.waiting} waiting`} />
      <StatTile
        label="Reply rate"
        value={formatRate(outcomes.reply_rate)}
        hint={`${outcomes.replied} of ${outcomes.sent} replied`}
      />
      <StatTile
        label="Win rate"
        value={formatRate(outcomes.win_rate)}
        hint={`${outcomes.hired} of ${outcomes.sent} hired`}
      />
      <StatTile label="Earned" value={formatPkr(earnings.total_pkr)} />
    </dl>
  );
}
