import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { NicheChart } from "./niche-chart";

const backend = {
  niche: "Backend",
  sent: 4,
  replied: 2,
  hired: 1,
  lost: 1,
  waiting: 1,
  reply_rate: 0.5,
  win_rate: 0.25,
};

describe("NicheChart", () => {
  afterEach(cleanup);

  it("sizes one bar per rate and prints the numbers", () => {
    render(<NicheChart niches={[backend]} />);
    const widths = screen.getAllByTestId("rate-bar").map((bar) => bar.style.width);
    expect(widths).toEqual(["50%", "25%"]);
    expect(screen.getByText("50%")).toBeTruthy();
    expect(screen.getByTitle("1 of 4 hired")).toBeTruthy();
  });

  it("says so when nothing was sent", () => {
    render(<NicheChart niches={[]} />);
    expect(screen.getByText("No proposals sent yet.")).toBeTruthy();
  });
});
