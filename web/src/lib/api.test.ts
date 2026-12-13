import { describe, expect, it, vi } from "vitest";
import { ApiError, buildJobsUrl, fetchJobs } from "./api";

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
