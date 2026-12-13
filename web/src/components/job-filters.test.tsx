import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { JobFilters } from "./job-filters";

const values = { q: "react", platform: "upwork", sort: "newest", min_score: "6", hide_high: true };

describe("JobFilters", () => {
  it("reflects the current filter values", () => {
    render(<JobFilters values={values} />);
    expect((screen.getByPlaceholderText("react, scraping...") as HTMLInputElement).value).toBe(
      "react",
    );
    expect((screen.getByLabelText("Platform") as HTMLSelectElement).value).toBe("upwork");
    expect((screen.getByLabelText("Min score") as HTMLSelectElement).value).toBe("6");
    expect((screen.getByLabelText("Hide high red flags") as HTMLInputElement).checked).toBe(true);
  });
});
