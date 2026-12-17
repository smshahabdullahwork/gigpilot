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

export interface Budget {
  type: "fixed" | "hourly";
  min: number | null;
  max: number | null;
  currency: string;
}

export interface ClientStats {
  payment_verified: boolean | null;
  rating: number | null;
  reviews: number | null;
  total_spent: number | null;
  hires: number | null;
  country: string | null;
}

export interface ParsedJob {
  title: string | null;
  budget: Budget | null;
  skills: string[];
  duration: string | null;
  level: "entry" | "intermediate" | "expert" | null;
  client: ClientStats;
  proposals: string | null;
  connects: number | null;
  remote: boolean | null;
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
  parsed?: ParsedJob | null;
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

export interface ProposalParts {
  hook: string;
  proof: string;
  plan: string;
  question: string;
}

export interface Critique {
  specificity: number;
  relevance: number;
  cliches: number;
  length: number;
  overall: number;
  issues: string[];
}

export type ProposalStatus = "draft" | "approved" | "sent" | "replied" | "hired" | "lost";

export interface Proposal {
  id: number;
  job_id: number;
  body: string;
  status: ProposalStatus;
  next_statuses: ProposalStatus[];
  parts: ProposalParts | null;
  tone: string | null;
  length: string | null;
  projects_used: { item_id: number; title: string; kind: string }[] | null;
  critique: Critique | null;
  first_score: number | null;
  revisions: number;
  created_at: string;
  sent_at: string | null;
  replied_at: string | null;
  closed_at: string | null;
  connects_spent: number | null;
  earned_amount: number | null;
  earned_currency: string | null;
}

export interface Outcomes {
  sent: number;
  replied: number;
  hired: number;
  lost: number;
  waiting: number;
  reply_rate: number | null;
  win_rate: number | null;
}

export interface NicheOutcomes extends Outcomes {
  niche: string;
}

export interface ConnectsRoi {
  proposals: number;
  connects: number;
  cost_pkr: number | null;
  earned_pkr: number;
  earned_per_connect_pkr: number | null;
  roi: number | null;
  missing_connects: number;
}

export interface MonthEarnings {
  month: string;
  pkr: number;
}

export interface Earnings {
  total_pkr: number;
  by_month: MonthEarnings[];
  unconverted: string[];
}

export interface AnalyticsReport {
  outcomes: Outcomes;
  niches: NicheOutcomes[];
  connects: ConnectsRoi;
  earnings: Earnings;
}

export interface NotificationSettings {
  enabled: boolean;
  configured: boolean;
  min_score: number;
}

export interface DayCost {
  day: string;
  calls: number;
  cached_calls: number;
  prompt_tokens: number;
  completion_tokens: number;
  cost_usd: number;
}

export interface CostReport {
  days: DayCost[];
  total_calls: number;
  total_cached_calls: number;
  total_cost_usd: number;
  today_cost_usd: number;
}
