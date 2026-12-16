import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { ConnectsSummary } from "./connects-summary";

const roi = {
  proposals: 2,
  connects: 20,
  cost_pkr: 840,
  earned_pkr: 8400,
  earned_per_connect_pkr: 420,
  roi: 9,
  missing_connects: 0,
};

describe("ConnectsSummary", () => {
  afterEach(cleanup);

  it("shows spend, cost and a signed return", () => {
    render(<ConnectsSummary connects={roi} />);
    expect(screen.getByText("Rs 840")).toBeTruthy();
    expect(screen.getByText("+900%")).toBeTruthy();
    expect(screen.queryByText(/Left out/)).toBeNull();
  });

  it("shows a loss and mentions proposals it could not count", () => {
    render(<ConnectsSummary connects={{ ...roi, roi: -1, missing_connects: 3 }} />);
    expect(screen.getByText("-100%")).toBeTruthy();
    expect(screen.getByText(/3 sent proposals with/)).toBeTruthy();
  });

  it("uses the singular for one uncounted proposal", () => {
    render(<ConnectsSummary connects={{ ...roi, missing_connects: 1 }} />);
    expect(screen.getByText(/1 sent proposal with/)).toBeTruthy();
  });

  it("shows a dash when the return is unknown", () => {
    render(
      <ConnectsSummary
        connects={{ ...roi, connects: 0, cost_pkr: null, earned_per_connect_pkr: null, roi: null }}
      />,
    );
    expect(screen.getAllByText("–")).toHaveLength(3);
  });
});
