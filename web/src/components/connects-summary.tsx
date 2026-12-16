import { StatTile } from "@/components/ui/stat-tile";
import { formatPkr } from "@/lib/format";
import type { ConnectsRoi } from "@/lib/types";

function formatRoi(roi: number | null): string {
  if (roi === null) return "–";
  return `${roi > 0 ? "+" : ""}${Math.round(roi * 100).toLocaleString("en-US")}%`;
}

export function ConnectsSummary({ connects }: { connects: ConnectsRoi }) {
  return (
    <div className="space-y-3">
      <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatTile
          label="Connects spent"
          value={connects.connects.toLocaleString("en-US")}
          hint={`on ${connects.proposals} proposals`}
        />
        <StatTile label="Cost" value={formatPkr(connects.cost_pkr)} />
        <StatTile label="Earned per connect" value={formatPkr(connects.earned_per_connect_pkr)} />
        <StatTile label="Return" value={formatRoi(connects.roi)} hint="(earned − cost) / cost" />
      </dl>
      {connects.missing_connects > 0 && (
        <p className="text-sm text-slate-500">
          Left out: {connects.missing_connects} sent{" "}
          {connects.missing_connects === 1 ? "proposal" : "proposals"} with no connects recorded.
        </p>
      )}
    </div>
  );
}
