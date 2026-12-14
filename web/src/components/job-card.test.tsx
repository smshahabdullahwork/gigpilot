import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { JobCard } from "./job-card";
import type { Job } from "@/lib/types";

const crit = { score: 8, reason: "" };
const base: Job = {
  id: 1,
  title: "React dashboard",
  raw_text: "Build a dashboard in React",
  url: null,
  platform: "upwork",
  seen_count: 3,
  created_at: "2026-01-01T00:00:00Z",
  last_seen_at: "2026-01-02T00:00:00Z",
  analysis: { skill_fit: crit, budget: crit, client_quality: crit, competition: crit, overall: 8 },
  red_flags: {
    flags: [{ code: "x", severity: "high", reason: "r", evidence: "", source: "rules" }],
    max_severity: "high",
  },
};

describe("JobCard", () => {
  afterEach(cleanup);

  it("renders title, score, platform and flags", () => {
    render(<JobCard job={base} />);
    expect(screen.getByText("React dashboard")).toBeTruthy();
    expect(screen.getByText("8.0 / 10")).toBeTruthy();
    expect(screen.getByText("upwork")).toBeTruthy();
    expect(screen.getByText("1 red flag (high)")).toBeTruthy();
    expect(screen.getByText("seen 3x")).toBeTruthy();
  });

  it("falls back for untitled, unscored jobs", () => {
    render(<JobCard job={{ ...base, title: null, analysis: null, red_flags: null }} />);
    expect(screen.getByText("Untitled job")).toBeTruthy();
    expect(screen.getByText("not scored")).toBeTruthy();
  });

  it("links to the job detail page", () => {
    render(<JobCard job={base} />);
    const link = screen.getByText("React dashboard").closest("a");
    expect(link?.getAttribute("href")).toBe(`/jobs/${base.id}`);
  });
});
