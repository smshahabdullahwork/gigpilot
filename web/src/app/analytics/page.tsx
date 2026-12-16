import Link from "next/link";
import { ConnectsSummary } from "@/components/connects-summary";
import { EarningsChart } from "@/components/earnings-chart";
import { NicheChart } from "@/components/niche-chart";
import { OutcomeTiles } from "@/components/outcome-tiles";
import { PERIODS, parsePeriod } from "@/lib/analytics";
import { fetchAnalytics } from "@/lib/api";
import type { AnalyticsReport } from "@/lib/types";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-3">
      <h2 className="font-semibold">{title}</h2>
      {children}
    </section>
  );
}

export default async function Analytics({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const days = parsePeriod(Array.isArray(params.days) ? params.days[0] : params.days);

  let report: AnalyticsReport | null = null;
  try {
    report = await fetchAnalytics({ days });
  } catch {
    // Rendered as the error message below.
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-semibold">Analytics</h1>
        <nav className="flex flex-wrap gap-2" aria-label="Proposals sent in the last">
          {PERIODS.map((p) => {
            const active = p.value === String(days ?? "");
            return (
              <Link
                key={p.label}
                href={p.value ? `/analytics?days=${p.value}` : "/analytics"}
                aria-current={active ? "page" : undefined}
                className={`rounded-full px-3 py-1 text-sm ${
                  active ? "bg-slate-900 text-white" : "bg-slate-100 hover:bg-slate-200"
                }`}
              >
                {p.label}
              </Link>
            );
          })}
        </nav>
      </div>
      {!report ? (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">
          Could not reach the GigPilot API. Is the backend running?
        </p>
      ) : (
        <>
          <OutcomeTiles report={report} />
          <Section title="By niche">
            <NicheChart niches={report.niches} />
          </Section>
          <Section title="Earnings by month won">
            <EarningsChart earnings={report.earnings} />
          </Section>
          <Section title="Connects">
            <ConnectsSummary connects={report.connects} />
          </Section>
        </>
      )}
    </div>
  );
}
