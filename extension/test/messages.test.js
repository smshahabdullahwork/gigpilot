import assert from "node:assert/strict";
import { test } from "node:test";

import { describeResult } from "../src/messages.js";

test("describes a fresh capture", () => {
  const out = describeResult({ ok: true, platform: "upwork", job: { seen_count: 1 } });
  assert.deepEqual(out, { tone: "ok", text: "Captured from upwork." });
});

test("flags duplicates", () => {
  const out = describeResult({ ok: true, job: { seen_count: 2 } });
  assert.match(out.text, /already saved/);
});

test("describes failures", () => {
  assert.deepEqual(describeResult({ ok: false, error: "nope" }), { tone: "error", text: "nope" });
  assert.equal(describeResult(undefined).tone, "error");
});
