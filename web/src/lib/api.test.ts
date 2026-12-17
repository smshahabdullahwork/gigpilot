import { describe, expect, it, vi } from "vitest";
import {
  ApiError,
  buildJobsUrl,
  createProposal,
  fetchAnalytics,
  fetchDailyCosts,
  fetchJob,
  fetchJobs,
  fetchNotificationSettings,
  fetchProposals,
  fetchQueue,
  saveNotificationsEnabled,
  saveOutcome,
  saveProposalBody,
  setProposalStatus,
} from "./api";

describe("buildJobsUrl", () => {
  it("returns the bare path without a query", () => {
    expect(buildJobsUrl({}, "http://x")).toBe("http://x/jobs");
  });

  it("skips empty values and keeps the rest", () => {
    const url = buildJobsUrl({ platform: "upwork", q: "", limit: 10, offset: 0 }, "http://x");
    expect(url).toBe("http://x/jobs?platform=upwork&limit=10&offset=0");
  });
});

describe("fetchJobs", () => {
  it("returns the parsed page", async () => {
    const page = { items: [], total: 0, limit: 20, offset: 0 };
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => page });
    await expect(fetchJobs({}, fake as unknown as typeof fetch)).resolves.toEqual(page);
  });

  it("throws ApiError on a failed response", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: false, status: 500 });
    await expect(fetchJobs({}, fake as unknown as typeof fetch)).rejects.toBeInstanceOf(ApiError);
  });
});

describe("fetchJob", () => {
  it("requests the job by id", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 4 }) });
    await expect(fetchJob(4, fake as unknown as typeof fetch)).resolves.toEqual({ id: 4 });
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/jobs/4");
  });

  it("surfaces a 404 as ApiError with the status", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: false, status: 404 });
    await expect(fetchJob(4, fake as unknown as typeof fetch)).rejects.toMatchObject({
      status: 404,
    });
  });
});

describe("fetchProposals", () => {
  it("returns the drafts for a job", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => [{ id: 1 }] });
    await expect(fetchProposals(4, fake as unknown as typeof fetch)).resolves.toEqual([{ id: 1 }]);
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/jobs/4/proposals");
  });
});

describe("proposal mutations", () => {
  it("posts options to create a proposal", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 2 }) });
    await createProposal(4, { tone: "friendly" }, fake as unknown as typeof fetch);
    const [url, init] = fake.mock.calls[0];
    expect(url).toBe("http://localhost:8000/jobs/4/proposals");
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ tone: "friendly" });
  });

  it("patches the body when saving an edit", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 2 }) });
    await saveProposalBody(4, 2, "new text", fake as unknown as typeof fetch);
    const [url, init] = fake.mock.calls[0];
    expect(url).toBe("http://localhost:8000/jobs/4/proposals/2");
    expect(init.method).toBe("PATCH");
    expect(JSON.parse(init.body)).toEqual({ body: "new text" });
  });
});
describe("approval queue calls", () => {
  it("fetches the queue with and without a status filter", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => [] });
    await fetchQueue(undefined, fake as unknown as typeof fetch);
    await fetchQueue("approved", fake as unknown as typeof fetch);
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/proposals");
    expect(fake.mock.calls[1][0]).toBe("http://localhost:8000/proposals?status=approved");
  });

  it("posts the new status", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 2 }) });
    await setProposalStatus(4, 2, "sent", fake as unknown as typeof fetch);
    const [url, init] = fake.mock.calls[0];
    expect(url).toBe("http://localhost:8000/jobs/4/proposals/2/status");
    expect(JSON.parse(init.body)).toEqual({ status: "sent" });
  });

  it("throws on a 409 conflict", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: false, status: 409 });
    await expect(
      setProposalStatus(4, 2, "sent", fake as unknown as typeof fetch),
    ).rejects.toMatchObject({ status: 409 });
  });
});

describe("fetchAnalytics", () => {
  it("sends only the filters that are set", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) });
    await fetchAnalytics({ platform: "" }, fake as unknown as typeof fetch);
    await fetchAnalytics({ days: 30, platform: "upwork" }, fake as unknown as typeof fetch);
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/analytics");
    expect(fake.mock.calls[1][0]).toBe("http://localhost:8000/analytics?days=30&platform=upwork");
  });
});

describe("fetchDailyCosts", () => {
  it("asks for the number of days", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ days: [] }) });
    await fetchDailyCosts(14, fake as unknown as typeof fetch);
    await fetchDailyCosts(undefined, fake as unknown as typeof fetch);
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/costs/daily?days=14");
    expect(fake.mock.calls[1][0]).toBe("http://localhost:8000/costs/daily?days=7");
  });
});

describe("notification settings", () => {
  it("reads the current settings", async () => {
    const body = { enabled: false, configured: true, min_score: 8 };
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => body });
    const result = await fetchNotificationSettings(fake as unknown as typeof fetch);
    expect(fake.mock.calls[0][0]).toBe("http://localhost:8000/settings/notifications");
    expect(result).toEqual(body);
  });

  it("puts the toggle", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ enabled: true }) });
    await saveNotificationsEnabled(true, fake as unknown as typeof fetch);
    const [url, init] = fake.mock.calls[0];
    expect(url).toBe("http://localhost:8000/settings/notifications");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toEqual({ enabled: true });
  });
});

describe("saveOutcome", () => {
  it("puts the outcome on the proposal", async () => {
    const fake = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ id: 2 }) });
    const outcome = { earned_amount: 500, earned_currency: "USD" };
    await saveOutcome(4, 2, outcome, fake as unknown as typeof fetch);
    const [url, init] = fake.mock.calls[0];
    expect(url).toBe("http://localhost:8000/jobs/4/proposals/2/outcome");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toEqual(outcome);
  });
});
