import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { EarningsChart } from "./earnings-chart";

const months = [
  { month: "2026-11", pkr: 140000 },
  { month: "2026-12", pkr: 0 },
  { month: "2027-01", pkr: 280000 },
];

describe("EarningsChart", () => {
  afterEach(cleanup);

  it("scales columns to the best month and labels only that one", () => {
    render(<EarningsChart earnings={{ total_pkr: 420000, by_month: months, unconverted: [] }} />);
    const heights = screen.getAllByTestId("month-column").map((c) => parseFloat(c.style.height));
    expect(heights[0]).toBeCloseTo(heights[2] / 2);
    expect(heights[1]).toBe(0);
    expect(screen.getByText("Rs 280K")).toBeTruthy();
    expect(screen.queryByText("Rs 140K")).toBeNull();
  });

  it("draws the last 12 months but keeps all of them in the table", () => {
    const many = Array.from({ length: 14 }, (_, i) => ({
      month: `${2025 + Math.floor(i / 12)}-${String((i % 12) + 1).padStart(2, "0")}`,
      pkr: 1000 + i,
    }));
    render(<EarningsChart earnings={{ total_pkr: 1, by_month: many, unconverted: [] }} />);
    expect(screen.getAllByTestId("month-column")).toHaveLength(12);
    expect(screen.getAllByRole("row", { hidden: true })).toHaveLength(14);
  });

  it("explains how to get earnings and which currencies were skipped", () => {
    render(<EarningsChart earnings={{ total_pkr: 0, by_month: [], unconverted: ["CAD"] }} />);
    expect(screen.getByText(/No earnings yet/)).toBeTruthy();
    expect(screen.getByText(/earnings in CAD/)).toBeTruthy();
  });
});
