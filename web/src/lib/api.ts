import type {
  AnalyticsReport,
  CostReport,
  Job,
  JobPage,
  JobSort,
  NotificationSettings,
  Proposal,
  ProposalStatus,
} from "./types";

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

async function request<T>(path: string, init: RequestInit, fetchImpl: typeof fetch): Promise<T> {
  const res = await fetchImpl(`${API_URL}${path}`, { cache: "no-store", ...init });
  if (!res.ok) throw new ApiError(res.status, `Request failed with ${res.status}`);
  return (await res.json()) as T;
}

export function fetchJob(id: number, fetchImpl: typeof fetch = fetch): Promise<Job> {
  return request<Job>(`/jobs/${id}`, {}, fetchImpl);
}

export function fetchProposals(jobId: number, fetchImpl: typeof fetch = fetch): Promise<Proposal[]> {
  return request<Proposal[]>(`/jobs/${jobId}/proposals`, {}, fetchImpl);
}

export interface ProposalOptions {
  tone?: "professional" | "friendly" | "concise";
  length?: "short" | "medium" | "long";
}

export function createProposal(
  jobId: number,
  options: ProposalOptions = {},
  fetchImpl: typeof fetch = fetch,
): Promise<Proposal> {
  return request<Proposal>(
    `/jobs/${jobId}/proposals`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(options),
    },
    fetchImpl,
  );
}

export function saveProposalBody(
  jobId: number,
  proposalId: number,
  body: string,
  fetchImpl: typeof fetch = fetch,
): Promise<Proposal> {
  return request<Proposal>(
    `/jobs/${jobId}/proposals/${proposalId}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ body }),
    },
    fetchImpl,
  );
}
export function fetchQueue(
  status?: ProposalStatus,
  fetchImpl: typeof fetch = fetch,
): Promise<Proposal[]> {
  const qs = status ? `?status=${status}` : "";
  return request<Proposal[]>(`/proposals${qs}`, {}, fetchImpl);
}

export function setProposalStatus(
  jobId: number,
  proposalId: number,
  status: ProposalStatus,
  fetchImpl: typeof fetch = fetch,
): Promise<Proposal> {
  return request<Proposal>(
    `/jobs/${jobId}/proposals/${proposalId}/status`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    },
    fetchImpl,
  );
}

export interface AnalyticsQuery {
  days?: number;
  platform?: string;
}

export function fetchAnalytics(
  query: AnalyticsQuery = {},
  fetchImpl: typeof fetch = fetch,
): Promise<AnalyticsReport> {
  const params = new URLSearchParams();
  if (query.days) params.set("days", String(query.days));
  if (query.platform) params.set("platform", query.platform);
  const qs = params.toString();
  return request<AnalyticsReport>(`/analytics${qs ? `?${qs}` : ""}`, {}, fetchImpl);
}

export function fetchDailyCosts(days = 7, fetchImpl: typeof fetch = fetch): Promise<CostReport> {
  return request<CostReport>(`/costs/daily?days=${days}`, {}, fetchImpl);
}

export function fetchNotificationSettings(
  fetchImpl: typeof fetch = fetch,
): Promise<NotificationSettings> {
  return request<NotificationSettings>("/settings/notifications", {}, fetchImpl);
}

export function saveNotificationsEnabled(
  enabled: boolean,
  fetchImpl: typeof fetch = fetch,
): Promise<NotificationSettings> {
  return request<NotificationSettings>(
    "/settings/notifications",
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled }),
    },
    fetchImpl,
  );
}

export interface OutcomeInput {
  connects_spent?: number;
  earned_amount?: number;
  earned_currency?: string;
}

export function saveOutcome(
  jobId: number,
  proposalId: number,
  outcome: OutcomeInput,
  fetchImpl: typeof fetch = fetch,
): Promise<Proposal> {
  return request<Proposal>(
    `/jobs/${jobId}/proposals/${proposalId}/outcome`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(outcome),
    },
    fetchImpl,
  );
}
