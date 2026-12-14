import Link from "next/link";
import { QueueCard } from "@/components/queue-card";
import { fetchJobs, fetchQueue } from "@/lib/api";
import { isProposalStatus, STATUSES } from "@/lib/status";
import type { Proposal } from "@/lib/types";

export default async function Queue({
  searchParams,
}: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const raw = Array.isArray(params.status) ? params.status[0] : params.status;
  const status = raw && isProposalStatus(raw) ? raw : "draft";

  let proposals: Proposal[] = [];
  const titles = new Map<number, string | null>();
  let error: string | null = null;
  try {
    const [queue, jobs] = await Promise.all([fetchQueue(status), fetchJobs({ limit: 100 })]);
    proposals = queue;
    for (const job of jobs.items) titles.set(job.id, job.title);
  } catch {
    error = "Could not reach the GigPilot API. Is the backend running?";
  }

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Approval queue</h1>
      <nav className="flex flex-wrap gap-2" aria-label="Proposal status">
        {STATUSES.map((s) => (
          <Link
            key={s.value}
            href={`/queue?status=${s.value}`}
            className={`rounded-full px-3 py-1 text-sm ${
              s.value === status ? "bg-slate-900 text-white" : "bg-slate-100 hover:bg-slate-200"
            }`}
          >
            {s.label}
          </Link>
        ))}
      </nav>
      {error && <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}
      {!error && proposals.length === 0 && (
        <p className="text-slate-600">No {status} proposals.</p>
      )}
      <ul className="space-y-3">
        {proposals.map((p) => (
          <QueueCard key={`${p.id}-${p.status}`} initial={p} jobTitle={titles.get(p.job_id)} />
        ))}
      </ul>
    </div>
  );
}
