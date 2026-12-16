import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ProposalEditor } from "./proposal-editor";
import * as api from "@/lib/api";
import type { Proposal } from "@/lib/types";

vi.mock("@/lib/api", () => ({
  createProposal: vi.fn(),
  saveProposalBody: vi.fn(),
}));

const draft = (id: number, body: string): Proposal => ({
  id,
  job_id: 1,
  body,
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
});

beforeEach(() => vi.resetAllMocks());
afterEach(cleanup);

describe("ProposalEditor", () => {
  it("offers to generate when there is no draft", () => {
    render(<ProposalEditor jobId={1} initial={null} />);
    expect(screen.queryByLabelText("Proposal text")).toBeNull();
    expect(screen.getByText("Generate")).toBeTruthy();
  });

  it("saves an edit only once the text changed", async () => {
    vi.mocked(api.saveProposalBody).mockResolvedValue(draft(5, "better text"));
    render(<ProposalEditor jobId={1} initial={draft(5, "first")} />);
    const save = screen.getByText("Save edit") as HTMLButtonElement;
    expect(save.disabled).toBe(true);
    fireEvent.change(screen.getByLabelText("Proposal text"), { target: { value: "better text" } });
    expect(save.disabled).toBe(false);
    fireEvent.click(save);
    await waitFor(() => expect(screen.getByText("Saved.")).toBeTruthy());
    expect(api.saveProposalBody).toHaveBeenCalledWith(1, 5, "better text");
  });

  it("regenerates with the chosen tone and length", async () => {
    vi.mocked(api.createProposal).mockResolvedValue(draft(6, "fresh draft"));
    render(<ProposalEditor jobId={1} initial={draft(5, "old")} />);
    fireEvent.change(screen.getByLabelText("Tone"), { target: { value: "friendly" } });
    fireEvent.change(screen.getByLabelText("Length"), { target: { value: "short" } });
    fireEvent.click(screen.getByText("Regenerate"));
    await waitFor(() => expect(screen.getByText("New draft written.")).toBeTruthy());
    expect(api.createProposal).toHaveBeenCalledWith(1, { tone: "friendly", length: "short" });
    expect((screen.getByLabelText("Proposal text") as HTMLTextAreaElement).value).toBe(
      "fresh draft",
    );
  });

  it("shows an error when regenerating fails", async () => {
    vi.mocked(api.createProposal).mockRejectedValue(new Error("boom"));
    render(<ProposalEditor jobId={1} initial={null} />);
    fireEvent.click(screen.getByText("Generate"));
    await waitFor(() => expect(screen.getByText("Could not write a new draft.")).toBeTruthy());
  });
});
