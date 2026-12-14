import { describe, expect, it } from "vitest";
import { actionLabel, isProposalStatus, statusLabel } from "./status";

describe("status helpers", () => {
  it("labels statuses and actions", () => {
    expect(statusLabel("replied")).toBe("Replied");
    expect(actionLabel("approved")).toBe("Approve");
    expect(actionLabel("draft")).toBe("Back to draft");
  });

  it("recognises only real statuses", () => {
    expect(isProposalStatus("sent")).toBe(true);
    expect(isProposalStatus("bogus")).toBe(false);
    expect(isProposalStatus("")).toBe(false);
  });
});
