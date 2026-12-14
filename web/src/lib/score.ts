import type { Job, JobAnalysis, Severity } from "./types";

export type ScoreTone = "great" | "good" | "meh" | "poor" | "unscored";

export function scoreTone(overall: number | null | undefined): ScoreTone {
  if (overall === null || overall === undefined) return "unscored";
  if (overall >= 8) return "great";
  if (overall >= 6) return "good";
  if (overall >= 4) return "meh";
  return "poor";
}

export function jobScore(job: Job): number | null {
  return job.analysis?.overall ?? null;
}

export function filterByMinScore(jobs: Job[], min: number): Job[] {
  if (min <= 0) return jobs;
  return jobs.filter((j) => (jobScore(j) ?? -1) >= min);
}

export function filterByRedFlags(jobs: Job[], hideSeverity: Severity | null): Job[] {
  if (!hideSeverity) return jobs;
  return jobs.filter((j) => {
    const sev = j.red_flags?.max_severity;
    return !sev || sev !== hideSeverity;
  });
}

export const CRITERIA = [
  { key: "skill_fit", label: "Skill fit" },
  { key: "budget", label: "Budget" },
  { key: "client_quality", label: "Client quality" },
  { key: "competition", label: "Competition" },
] as const;

export function breakdownRows(analysis: JobAnalysis | null | undefined) {
  if (!analysis) return [];
  return CRITERIA.map(({ key, label }) => ({
    key,
    label,
    score: analysis[key].score,
    reason: analysis[key].reason,
    tone: scoreTone(analysis[key].score),
  }));
}
