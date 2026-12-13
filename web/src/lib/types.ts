export type Severity = "low" | "medium" | "high";

export interface CriterionScore {
  score: number;
  reason: string;
}

export interface JobAnalysis {
  skill_fit: CriterionScore;
  budget: CriterionScore;
  client_quality: CriterionScore;
  competition: CriterionScore;
  overall: number;
}

export interface RedFlag {
  code: string;
  severity: Severity;
  reason: string;
  evidence: string;
  source: string;
}

export interface RedFlagReport {
  flags: RedFlag[];
  max_severity: Severity | null;
}

export interface Job {
  id: number;
  title: string | null;
  raw_text: string;
  url: string | null;
  platform: string | null;
  seen_count: number;
  created_at: string;
  last_seen_at: string;
  analysis: JobAnalysis | null;
  red_flags: RedFlagReport | null;
}

export interface JobPage {
  items: Job[];
  total: number;
  limit: number;
  offset: number;
}

export type JobSort = "newest" | "last_seen";
