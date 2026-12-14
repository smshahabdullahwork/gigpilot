import Link from "next/link";
import { notFound } from "next/navigation";
import { ParsedFields } from "@/components/parsed-fields";
import { ProposalEditor } from "@/components/proposal-editor";
import { RedFlagList } from "@/components/red-flag-list";
import { ScoreBadge } from "@/components/score-badge";
import { ScoreBreakdown } from "@/components/score-breakdown";
import { Badge } from "@/components/ui/badge";
import { ApiError, fetchJob, fetchProposals } from "@/lib/api";
import { jobScore } from "@/lib/score";
import type { Job, Proposal } from "@/lib/types";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-3 rounded-lg border border-slate-200 p-4">
      <h2 className="font-medium">{title}</h2>
      {children}
    </section>
  );
}

export default async function JobDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const jobId = Number(id);
  if (!Number.isInteger(jobId) || jobId < 1) notFound();

  let job: Job;
  let proposals: Proposal[] = [];
  try {
    job = await fetchJob(jobId);
    proposals = await fetchProposals(jobId);
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) notFound();
    return (
      <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">
        Could not reach the GigPilot API. Is the backend running?
      </p>
    );
  }

  return (
    <div className="space-y-6">
      <Link href="/" className="text-sm text-slate-500 hover:underline">
        ← All jobs
      </Link>
      <header className="flex items-start justify-between gap-3">
        <div className="space-y-2">
          <h1 className="text-xl font-semibold">{job.title ?? "Untitled job"}</h1>
          <div className="flex flex-wrap items-center gap-2">
            {job.platform && <Badge>{job.platform}</Badge>}
            {job.url && (
              <a href={job.url} className="text-sm text-blue-700 hover:underline" rel="noreferrer">
                Open original posting
              </a>
            )}
          </div>
        </div>
        <ScoreBadge score={jobScore(job)} />
      </header>
      <div className="grid gap-4 md:grid-cols-2">
        <Section title="Score breakdown">
          <ScoreBreakdown analysis={job.analysis} />
        </Section>
        <Section title="Red flags">
          <RedFlagList report={job.red_flags} />
        </Section>
      </div>
      <Section title="Parsed details">
        <ParsedFields parsed={job.parsed} />
      </Section>
      <Section title="Proposal">
        <ProposalEditor jobId={job.id} initial={proposals[0] ?? null} />
      </Section>
      <Section title="Original posting">
        <pre className="whitespace-pre-wrap text-sm text-slate-700">{job.raw_text}</pre>
      </Section>
    </div>
  );
}
