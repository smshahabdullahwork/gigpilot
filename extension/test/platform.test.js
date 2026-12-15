import assert from "node:assert/strict";
import { test } from "node:test";

import { detectPlatform } from "../src/platform.js";

test("detects supported platforms", () => {
  assert.equal(detectPlatform("https://www.upwork.com/jobs/~0123"), "upwork");
  assert.equal(detectPlatform("https://www.linkedin.com/jobs/view/1"), "linkedin");
  assert.equal(detectPlatform("https://www.fiverr.com/requests/1"), "fiverr");
});

test("rejects lookalike and invalid urls", () => {
  assert.equal(detectPlatform("https://notupwork.com/jobs"), null);
  assert.equal(detectPlatform("https://example.com/upwork.com"), null);
  assert.equal(detectPlatform("not a url"), null);
});
