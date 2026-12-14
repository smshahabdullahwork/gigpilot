import { describe, expect, it } from "vitest";
import { formatBudget, formatClient } from "./format";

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
