import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { ScoreBreakdown } from "./score-breakdown";

const analysis = {
  skill_fit: { score: 8, reason: "Skills match your CV" },
  budget: { score: 4, reason: "Low for the scope" },
  client_quality: { score: 5, reason: "No data" },
  competition: { score: 10, reason: "Few proposals" },
  overall: 6.6,
};

describe("ScoreBreakdown", () => {
  afterEach(cleanup);

  it("renders a bar and reason per criterion", () => {
    render(<ScoreBreakdown analysis={analysis} />);
    expect(screen.getAllByRole("meter")).toHaveLength(4);
    expect(screen.getByLabelText("Budget").getAttribute("aria-valuenow")).toBe("4");
    expect(screen.getByText("Skills match your CV")).toBeTruthy();
  });

  it("sizes the bar from the score", () => {
    render(<ScoreBreakdown analysis={analysis} />);
    const fill = screen.getByLabelText("Skill fit").firstElementChild as HTMLElement;
    expect(fill.style.width).toBe("80%");
  });

  it("explains when there is no analysis", () => {
    render(<ScoreBreakdown analysis={null} />);
    expect(screen.getByText(/not been analyzed/)).toBeTruthy();
  });
});
