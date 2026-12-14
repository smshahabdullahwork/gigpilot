import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { RedFlagList } from "./red-flag-list";

afterEach(cleanup);

const flag = (code: string, severity: "low" | "medium" | "high", reason: string) => ({
  code,
  severity,
  reason,
  evidence: `evidence for ${code}`,
  source: "rule",
});

describe("RedFlagList", () => {
  it("lists the worst flags first with their evidence", () => {
    const report = {
      flags: [flag("a", "low", "Minor"), flag("b", "high", "Asks for upfront fee")],
      max_severity: "high" as const,
    };
    render(<RedFlagList report={report} />);
    const items = screen.getAllByRole("listitem");
    expect(items[0].textContent).toContain("Asks for upfront fee");
    expect(items[1].textContent).toContain("Minor");
    expect(screen.getByText("evidence for b")).toBeTruthy();
  });

  it("says when the posting is clean", () => {
    render(<RedFlagList report={{ flags: [], max_severity: null }} />);
    expect(screen.getByText("No red flags found.")).toBeTruthy();
  });

  it("says when flags were never checked", () => {
    render(<RedFlagList report={null} />);
    expect(screen.getByText(/not been checked/)).toBeTruthy();
  });
});
