import { formatRate } from "@/lib/format";
import type { NicheOutcomes } from "@/lib/types";

function RateBar({ rate, label }: { rate: number | null; label: string }) {
  return (
    <div className="flex items-center gap-2" title={label}>
      <div className="h-3 flex-1 bg-slate-100">
        <div
          data-testid="rate-bar"
          className="h-3 rounded-r bg-chart"
          style={{ width: `${(rate ?? 0) * 100}%` }}
        />
      </div>
      <span className="w-10 text-right tabular-nums">{formatRate(rate)}</span>
    </div>
  );
}

/** A table with the bars inside its cells, so every value is readable without the chart. */
export function NicheChart({ niches }: { niches: NicheOutcomes[] }) {
  if (niches.length === 0) {
    return <p className="text-sm text-slate-500">No proposals sent yet.</p>;
  }
  return (
    <table className="w-full table-fixed text-sm">
      <thead className="text-left text-slate-600">
        <tr>
          <th className="w-1/4 pb-2 font-medium">Niche</th>
          <th className="w-14 pb-2 pr-4 text-right font-medium">Sent</th>
          <th className="pb-2 pr-4 font-medium">Reply rate</th>
          <th className="pb-2 font-medium">Win rate</th>
        </tr>
      </thead>
      <tbody>
        {niches.map((n) => (
          <tr key={n.niche} className="border-t border-slate-200">
            <th className="py-2 pr-2 text-left font-normal">{n.niche}</th>
            <td className="py-2 pr-4 text-right tabular-nums">{n.sent}</td>
            <td className="py-2 pr-4">
              <RateBar rate={n.reply_rate} label={`${n.replied} of ${n.sent} replied`} />
            </td>
            <td className="py-2">
              <RateBar rate={n.win_rate} label={`${n.hired} of ${n.sent} hired`} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
