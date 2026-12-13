import type { JobPage, JobSort } from "./types";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface JobQuery {
  platform?: string;
  q?: string;
  sort?: JobSort;
  limit?: number;
  offset?: number;
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export function buildJobsUrl(query: JobQuery = {}, base: string = API_URL): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== "") params.set(key, String(value));
  }
  const qs = params.toString();
  return `${base}/jobs${qs ? `?${qs}` : ""}`;
}

export async function fetchJobs(
  query: JobQuery = {},
  fetchImpl: typeof fetch = fetch,
): Promise<JobPage> {
  const res = await fetchImpl(buildJobsUrl(query), { cache: "no-store" });
  if (!res.ok) throw new ApiError(res.status, `Request failed with ${res.status}`);
  return (await res.json()) as JobPage;
}
