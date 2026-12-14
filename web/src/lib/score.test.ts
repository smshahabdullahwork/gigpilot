import { describe, expect, it } from "vitest";
import { breakdownRows, filterByMinScore, filterByRedFlags, scoreTone } from "./score";
import type { Job, Severity } from "./types";

function job(id: number, overall: number | null, sev: Severity | null = null): Job {
  const crit = { score: 5, reason: "" };
  return {
    id,
    title: `job ${id}`,
    raw_text: "",
    url: null,
    platform: "upwork",
    seen_count: 1,
    created_at: "2026-01-01T00:00:00Z",
    last_seen_at: "2026-01-01T00:00:00Z",
    analysis:
      overall === null
        ? null
        : { skill_fit: crit, budget: crit, client_quality: crit, competition: crit, overall },
    red_flags: sev ? { flags: [], max_severity: sev } : null,
  };
}

describe("scoreTone", () => {
  it("buckets scores", () => {
    expect(scoreTone(9)).toBe("great");
    expect(scoreTone(8)).toBe("great");
    expect(scoreTone(6.5)).toBe("good");
    expect(scoreTone(4)).toBe("meh");
    expect(scoreTone(1)).toBe("poor");
    expect(scoreTone(null)).toBe("unscored");
  });
});

describe("filterByMinScore", () => {
  const jobs = [job(1, 9), job(2, 5), job(3, null)];

  it("keeps everything at zero", () => {
    expect(filterByMinScore(jobs, 0)).toHaveLength(3);
  });

  it("drops low and unscored jobs", () => {
    expect(filterByMinScore(jobs, 6).map((j) => j.id)).toEqual([1]);
  });
});

describe("filterByRedFlags", () => {
  const jobs = [job(1, 9, "high"), job(2, 7, "low"), job(3, 8)];

  it("hides jobs with the chosen severity", () => {
    expect(filterByRedFlags(jobs, "high").map((j) => j.id)).toEqual([2, 3]);
  });

  it("is a no-op when nothing is chosen", () => {
    expect(filterByRedFlags(jobs, null)).toHaveLength(3);
  });
});

describe("breakdownRows", () => {
  const analysis = {
    skill_fit: { score: 9, reason: "matches" },
    budget: { score: 5, reason: "ok" },
    client_quality: { score: 3, reason: "new" },
    competition: { score: 7, reason: "few" },
    overall: 6.5,
  };

  it("returns one row per criterion in a fixed order with tones", () => {
    const rows = breakdownRows(analysis);
    expect(rows.map((r) => r.label)).toEqual([
      "Skill fit",
      "Budget",
      "Client quality",
      "Competition",
    ]);
    expect(rows.map((r) => r.tone)).toEqual(["great", "meh", "poor", "good"]);
    expect(rows[0].reason).toBe("matches");
  });

  it("is empty without an analysis", () => {
    expect(breakdownRows(null)).toEqual([]);
  });
});
