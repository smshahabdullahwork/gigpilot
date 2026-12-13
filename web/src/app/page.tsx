import { JobCard } from "@/components/job-card";
import { JobFilters } from "@/components/job-filters";
import { fetchJobs } from "@/lib/api";
import { filterByMinScore, filterByRedFlags } from "@/lib/score";
import type { JobPage, JobSort } from "@/lib/types";

type Params = Record<string, string | string[] | undefined>;

function one(value: string | string[] | undefined): string {
  return (Array.isArray(value) ? value[0] : value) ?? "";
}

export default async function Home({ searchParams }: { searchParams: Promise<Params> }) {
  const params = await searchParams;
  const values = {
    q: one(params.q),
    platform: one(params.platform),
    sort: one(params.sort) || "newest",
    min_score: one(params.min_score) || "0",
    hide_high: one(params.hide_high) === "1",
  };

  let page: JobPage | null = null;
  let error: string | null = null;
  try {
    page = await fetchJobs({
      q: values.q,
      platform: values.platform,
      sort: values.sort as JobSort,
      limit: 100,
    });
  } catch {
    error = "Could not reach the GigPilot API. Is the backend running?";
  }

  const jobs = page
    ? filterByRedFlags(
        filterByMinScore(page.items, Number(values.min_score) || 0),
        values.hide_high ? "high" : null,
      )
    : [];

  return (
    <div className="space-y-6">
      <JobFilters values={values} />
      {error && <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}
      {page && (
        <p className="text-sm text-slate-500">
          Showing {jobs.length} of {page.total} jobs
        </p>
      )}
      {page && jobs.length === 0 && <p className="text-slate-600">No jobs match these filters.</p>}
      <ul className="space-y-3">
        {jobs.map((job) => (
          <JobCard key={job.id} job={job} />
        ))}
      </ul>
    </div>
  );
}
