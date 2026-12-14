import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { RedFlagBadge } from "@/components/red-flag-badge";
import { ScoreBadge } from "@/components/score-badge";
import { jobScore } from "@/lib/score";
import type { Job } from "@/lib/types";

export function JobCard({ job }: { job: Job }) {
  const excerpt = job.raw_text.replace(/\s+/g, " ").slice(0, 180);
  return (
    <li className="rounded-lg border border-slate-200 p-4">
      <div className="flex items-start justify-between gap-3">
        <h2 className="font-medium">
          <Link href={`/jobs/${job.id}`} className="hover:underline">
            {job.title ?? "Untitled job"}
          </Link>
        </h2>
        <ScoreBadge score={jobScore(job)} />
      </div>
      <p className="mt-1 text-sm text-slate-600">{excerpt}</p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        {job.platform && <Badge>{job.platform}</Badge>}
        <RedFlagBadge report={job.red_flags} />
        {job.seen_count > 1 && <Badge>seen {job.seen_count}x</Badge>}
      </div>
    </li>
  );
}
