import { describe, expect, it } from "vitest";
import { parsePeriod } from "./analytics";

describe("parsePeriod", () => {
  it("accepts the offered periods", () => {
    expect(parsePeriod("90")).toBe(90);
  });

  it("treats missing or unknown values as all time", () => {
    for (const raw of [undefined, "", "7", "abc", "-30"]) expect(parsePeriod(raw)).toBeUndefined();
  });
});
