import { formatMonth, formatPkr, formatPkrShort } from "@/lib/format";
import type { Earnings } from "@/lib/types";

const MAX_COLUMNS = 12;

export function EarningsChart({ earnings }: { earnings: Earnings }) {
  const months = earnings.by_month;
  const shown = months.slice(-MAX_COLUMNS);
  const top = Math.max(...shown.map((m) => m.pkr), 1);
  const best = shown.findIndex((m) => m.pkr === top);

  return (
    <div className="space-y-3">
      {months.length === 0 ? (
        <p className="text-sm text-slate-500">
          No earnings yet. Mark a proposal as hired in the queue, then enter what it paid.
        </p>
      ) : (
        <>
          <ul className="flex items-end gap-2" aria-label="Earnings per month in PKR">
            {shown.map((m, i) => (
              <li
                key={m.month}
                tabIndex={0}
                aria-label={`${formatMonth(m.month)}: ${formatPkr(m.pkr)}`}
                className="group relative flex-1 text-center text-xs text-slate-600"
              >
                <span
                  role="tooltip"
                  className="pointer-events-none absolute left-1/2 top-0 z-10 hidden -translate-x-1/2 whitespace-nowrap rounded bg-slate-900 px-2 py-1 text-white group-hover:block group-focus:block"
                >
                  {formatMonth(m.month)}: {formatPkr(m.pkr)}
                </span>
                <div className="flex h-40 flex-col items-center justify-end border-b border-slate-300">
                  {i === best && <span className="mb-1 text-slate-900">{formatPkrShort(m.pkr)}</span>}
                  <div
                    data-testid="month-column"
                    className="w-full max-w-6 shrink-0 rounded-t bg-chart"
                    style={{ height: `${(m.pkr / top) * 85}%` }}
                  />
                </div>
                <span className="mt-1 block">{formatMonth(m.month).split(" ")[0]}</span>
              </li>
            ))}
          </ul>
          <details className="text-sm">
            <summary className="cursor-pointer text-slate-600">Show every month as a table</summary>
            <table className="mt-2">
              <tbody>
                {months.map((m) => (
                  <tr key={m.month}>
                    <th className="pr-6 text-left font-normal">{formatMonth(m.month)}</th>
                    <td className="text-right tabular-nums">{formatPkr(m.pkr)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </>
      )}
      {earnings.unconverted.length > 0 && (
        <p className="text-sm text-amber-800">
          Not counted: earnings in {earnings.unconverted.join(", ")}. Add a rate to PKR_RATES.
        </p>
      )}
    </div>
  );
}
