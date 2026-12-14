import type { ProposalStatus } from "./types";

export const STATUSES: { value: ProposalStatus; label: string }[] = [
  { value: "draft", label: "Draft" },
  { value: "approved", label: "Approved" },
  { value: "sent", label: "Sent" },
  { value: "replied", label: "Replied" },
  { value: "hired", label: "Hired" },
  { value: "lost", label: "Lost" },
];

const ACTIONS: Record<ProposalStatus, string> = {
  draft: "Back to draft",
  approved: "Approve",
  sent: "Mark sent",
  replied: "Got a reply",
  hired: "Hired",
  lost: "Mark lost",
};

export function statusLabel(status: ProposalStatus): string {
  return STATUSES.find((s) => s.value === status)?.label ?? status;
}

export function actionLabel(target: ProposalStatus): string {
  return ACTIONS[target];
}

export function isProposalStatus(value: string): value is ProposalStatus {
  return STATUSES.some((s) => s.value === value);
}
