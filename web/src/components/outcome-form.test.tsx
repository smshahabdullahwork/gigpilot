import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { OutcomeForm } from "./outcome-form";
import * as api from "@/lib/api";
import type { Proposal } from "@/lib/types";

vi.mock("@/lib/api", () => ({ saveOutcome: vi.fn() }));

const hired = {
  id: 3,
  job_id: 9,
  status: "hired",
  connects_spent: 12,
  earned_amount: null,
  earned_currency: null,
} as Proposal;

beforeEach(() => vi.resetAllMocks());
afterEach(cleanup);

describe("OutcomeForm", () => {
  it("saves connects and earnings for a hired proposal", async () => {
    vi.mocked(api.saveOutcome).mockResolvedValue(hired);
    render(<OutcomeForm proposal={hired} />);
    fireEvent.change(screen.getByLabelText("Earned"), { target: { value: "450.5" } });
    fireEvent.change(screen.getByLabelText("Currency"), { target: { value: "GBP" } });
    fireEvent.click(screen.getByText("Save"));
    await waitFor(() => expect(screen.getByText("Saved")).toBeTruthy());
    expect(api.saveOutcome).toHaveBeenCalledWith(9, 3, {
      connects_spent: 12,
      earned_amount: 450.5,
      earned_currency: "GBP",
    });
  });

  it("hides earnings until hired and leaves blank connects out", async () => {
    vi.mocked(api.saveOutcome).mockResolvedValue(hired);
    render(<OutcomeForm proposal={{ ...hired, status: "sent", connects_spent: null }} />);
    expect(screen.queryByLabelText("Earned")).toBeNull();
    fireEvent.click(screen.getByText("Save"));
    await waitFor(() => expect(api.saveOutcome).toHaveBeenCalledWith(9, 3, {}));
  });

  it("reports a failed save", async () => {
    vi.mocked(api.saveOutcome).mockRejectedValue(new Error("422"));
    render(<OutcomeForm proposal={hired} />);
    fireEvent.click(screen.getByText("Save"));
    await waitFor(() => expect(screen.getByText(/Could not save/)).toBeTruthy());
  });
});
