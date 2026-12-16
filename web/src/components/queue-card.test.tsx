import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { QueueCard } from "./queue-card";
import * as api from "@/lib/api";
import type { Proposal } from "@/lib/types";

vi.mock("@/lib/api", () => ({ setProposalStatus: vi.fn() }));

const draft: Proposal = {
  id: 3,
  job_id: 9,
  body: "Hi, I can build this.",
  status: "draft",
  next_statuses: ["approved", "lost"],
  parts: null,
  tone: null,
  length: null,
  projects_used: null,
  critique: null,
  first_score: null,
  revisions: 0,
  sent_at: null,
  replied_at: null,
  closed_at: null,
  connects_spent: null,
  earned_amount: null,
  earned_currency: null,
  created_at: "2026-01-01T00:00:00Z",
};

beforeEach(() => vi.resetAllMocks());
afterEach(cleanup);

describe("QueueCard", () => {
  it("shows the job, body, status and the allowed actions", () => {
    render(<QueueCard initial={draft} jobTitle="API job" />);
    expect(screen.getByText("API job").closest("a")?.getAttribute("href")).toBe("/jobs/9");
    expect(screen.getByText("Hi, I can build this.")).toBeTruthy();
    expect(screen.getByText("Draft")).toBeTruthy();
    expect(screen.getByText("Approve")).toBeTruthy();
    expect(screen.getByText("Mark lost")).toBeTruthy();
    expect(screen.queryByText("Mark sent")).toBeNull();
  });

  it("falls back to the job id without a title", () => {
    render(<QueueCard initial={draft} />);
    expect(screen.getByText("Job #9")).toBeTruthy();
  });

  it("applies the new status and its next actions", async () => {
    vi.mocked(api.setProposalStatus).mockResolvedValue({
      ...draft,
      status: "approved",
      next_statuses: ["draft", "sent", "lost"],
    });
    render(<QueueCard initial={draft} />);
    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => expect(screen.getByText("Mark sent")).toBeTruthy());
    expect(screen.getByText("Approved")).toBeTruthy();
    expect(api.setProposalStatus).toHaveBeenCalledWith(9, 3, "approved");
  });

  it("asks for connects once sent and for earnings once hired", () => {
    const sent = { ...draft, status: "sent" as const, sent_at: "2026-12-01T00:00:00Z" };
    const { rerender } = render(<QueueCard key="draft" initial={draft} />);
    expect(screen.queryByLabelText("Connects spent")).toBeNull();
    rerender(<QueueCard key="sent" initial={sent} />);
    expect(screen.getByLabelText("Connects spent")).toBeTruthy();
    expect(screen.queryByLabelText("Earned")).toBeNull();
    rerender(<QueueCard key="hired" initial={{ ...sent, status: "hired" }} />);
    expect(screen.getByLabelText("Earned")).toBeTruthy();
  });

  it("shows an error when the change is rejected", async () => {
    vi.mocked(api.setProposalStatus).mockRejectedValue(new Error("409"));
    render(<QueueCard initial={draft} />);
    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => expect(screen.getByText(/not allowed/)).toBeTruthy());
    expect(screen.getByText("Draft")).toBeTruthy();
  });
});
