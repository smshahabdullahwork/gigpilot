import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { ParsedFields } from "./parsed-fields";
import type { ParsedJob } from "@/lib/types";

afterEach(cleanup);

const parsed: ParsedJob = {
  title: "API dev",
  budget: { type: "fixed", min: 1500, max: 1500, currency: "USD" },
  skills: ["FastAPI", "PostgreSQL"],
  duration: "1 to 3 months",
  level: "expert",
  client: {
    payment_verified: true,
    rating: 4.9,
    reviews: 10,
    total_spent: 12000,
    hires: 8,
    country: "Germany",
  },
  proposals: "5 to 10",
  connects: 16,
  remote: true,
};

describe("ParsedFields", () => {
  it("shows the extracted fields", () => {
    render(<ParsedFields parsed={parsed} />);
    expect(screen.getByText("$1,500")).toBeTruthy();
    expect(screen.getByText("expert")).toBeTruthy();
    expect(screen.getByText("FastAPI")).toBeTruthy();
    expect(screen.getByText(/Payment verified · 4.9 rating/)).toBeTruthy();
  });

  it("falls back to not stated for missing fields", () => {
    const sparse = { ...parsed, budget: null, skills: [], duration: null, level: null };
    render(<ParsedFields parsed={sparse} />);
    expect(screen.getAllByText("Not stated").length).toBeGreaterThanOrEqual(4);
  });

  it("explains when the job was never parsed", () => {
    render(<ParsedFields parsed={null} />);
    expect(screen.getByText(/not been parsed/)).toBeTruthy();
  });
});
