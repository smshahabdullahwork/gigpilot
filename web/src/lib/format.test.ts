import { describe, expect, it } from "vitest";
import {
  formatBudget,
  formatClient,
  formatMonth,
  formatPkr,
  formatPkrShort,
  formatRate,
  formatUsd,
} from "./format";

describe("formatUsd", () => {
  it("shows cents normally and four decimals for sub-cent spend", () => {
    expect(formatUsd(0)).toBe("$0.00");
    expect(formatUsd(1.256)).toBe("$1.26");
    expect(formatUsd(0.0042)).toBe("$0.0042");
  });
});

const empty = {
  payment_verified: null,
  rating: null,
  reviews: null,
  total_spent: null,
  hires: null,
  country: null,
};

describe("formatBudget", () => {
  it("formats a fixed price", () => {
    expect(formatBudget({ type: "fixed", min: 1500, max: 1500, currency: "USD" })).toBe("$1,500");
  });

  it("formats an hourly range", () => {
    expect(formatBudget({ type: "hourly", min: 20, max: 40, currency: "USD" })).toBe(
      "$20 – $40/hr",
    );
  });

  it("handles other currencies and a one-sided range", () => {
    expect(formatBudget({ type: "fixed", min: 500, max: null, currency: "GBP" })).toBe("£500");
    expect(formatBudget({ type: "fixed", min: 5, max: null, currency: "CAD" })).toBe("CAD 5");
  });

  it("says when there is no budget", () => {
    expect(formatBudget(null)).toBe("Not stated");
    expect(formatBudget({ type: "fixed", min: null, max: null, currency: "USD" })).toBe(
      "Not stated",
    );
  });
});

describe("formatClient", () => {
  it("lists only the known facts", () => {
    expect(formatClient({ ...empty, payment_verified: true, rating: 4.86, hires: 12 })).toEqual([
      "Payment verified",
      "4.9 rating",
      "12 hires",
    ]);
  });

  it("is empty when nothing is known", () => {
    expect(formatClient(empty)).toEqual([]);
  });

  it("flags unverified payment", () => {
    expect(formatClient({ ...empty, payment_verified: false })).toEqual(["Payment not verified"]);
  });
});

describe("analytics formatting", () => {
  it("shows a dash for an unknown rate but 0% for a real zero", () => {
    expect(formatRate(null)).toBe("–");
    expect(formatRate(0)).toBe("0%");
    expect(formatRate(0.3333)).toBe("33%");
  });

  it("formats rupees in full and in short", () => {
    expect(formatPkr(1234567.4)).toBe("Rs 1,234,567");
    expect(formatPkr(null)).toBe("–");
    expect(formatPkrShort(45000)).toBe("Rs 45K");
    expect(formatPkrShort(1200000)).toBe("Rs 1.2M");
  });

  it("names the month in any timezone", () => {
    expect(formatMonth("2026-01")).toBe("Jan 2026");
    expect(formatMonth("2026-12")).toBe("Dec 2026");
  });
});
