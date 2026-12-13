import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ScoreBadge } from "./score-badge";

describe("ScoreBadge", () => {
  it("shows the score", () => {
    render(<ScoreBadge score={8.4} />);
    expect(screen.getByText("8.4 / 10")).toBeTruthy();
  });

  it("shows a placeholder when unscored", () => {
    render(<ScoreBadge score={null} />);
    expect(screen.getByText("not scored")).toBeTruthy();
  });
});
