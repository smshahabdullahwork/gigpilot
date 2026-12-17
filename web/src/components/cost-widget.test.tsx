import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import type { CostReport } from "@/lib/types";
import { CostWidget } from "./cost-widget";

afterEach(cleanup);

function day(date: string, cost: number) {
  return {
    day: date,
    calls: cost > 0 ? 2 : 0,
    cached_calls: 0,
    prompt_tokens: 0,
    completion_tokens: 0,
    cost_usd: cost,
  };
}

const report: CostReport = {
  days: [day("2026-12-15", 0), day("2026-12-16", 0.5), day("2026-12-17", 0.25)],
  total_calls: 4,
  total_cached_calls: 3,
  total_cost_usd: 0.75,
  today_cost_usd: 0.25,
};

describe("CostWidget", () => {
  it("shows today, the period total and cache savings", () => {
    render(<CostWidget report={report} />);
    expect(screen.getByText("$0.25")).toBeTruthy();
    expect(screen.getByText("$0.75")).toBeTruthy();
    expect(screen.getByText("Last 3 days")).toBeTruthy();
    expect(screen.getByText("3 answered from cache")).toBeTruthy();
  });

  it("scales the bars to the busiest day", () => {
    render(<CostWidget report={report} />);
    const heights = screen.getAllByTestId("cost-column").map((el) => el.style.height);
    expect(heights).toEqual(["0%", "100%", "50%"]);
  });

  it("draws no chart when nothing was spent", () => {
    render(<CostWidget report={{ ...report, days: [day("2026-12-17", 0)], total_cost_usd: 0 }} />);
    expect(screen.queryByTestId("cost-column")).toBeNull();
  });
});
