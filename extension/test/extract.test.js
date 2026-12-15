import assert from "node:assert/strict";
import { test } from "node:test";

import { extractJob } from "../src/extract.js";

function fakeDoc(map, body = "") {
  return {
    body: { innerText: body },
    querySelector: (sel) => (sel in map ? { innerText: map[sel] } : null),
  };
}

test("uses platform selectors for title and body", () => {
  const doc = fakeDoc({
    h1: "Build a FastAPI backend\nextra",
    '[data-test="Description"]': "We need a FastAPI developer for a month.",
  });
  const job = extractJob("upwork", doc);
  assert.equal(job.title, "Build a FastAPI backend");
  assert.equal(job.raw_text, "We need a FastAPI developer for a month.");
});

test("falls back to the page body when no selector matches", () => {
  const job = extractJob("fiverr", fakeDoc({}, "  whole page text here  "));
  assert.equal(job.title, null);
  assert.equal(job.raw_text, "whole page text here");
});

test("caps very long pages", () => {
  const job = extractJob("linkedin", fakeDoc({}, "x".repeat(60_000)));
  assert.equal(job.raw_text.length, 50_000);
});
