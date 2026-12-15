import assert from "node:assert/strict";
import { test } from "node:test";

import { captureTab } from "../src/capture.js";

const tab = { id: 3, url: "https://www.upwork.com/jobs/~01" };
const settings = async () => ({ apiUrl: "http://api" });
const page = { title: "T", raw_text: "A job description long enough to pass." };

test("sends the extracted page with url and platform", async () => {
  let sent;
  const out = await captureTab(tab, {
    loadSettings: settings,
    executeScript: async (opts) => {
      assert.equal(opts.target.tabId, 3);
      assert.deepEqual(opts.args, ["upwork"]);
      return [{ result: page }];
    },
    sendJob: async (url, payload) => {
      sent = { url, payload };
      return { ok: true, job: { id: 1 } };
    },
  });
  assert.deepEqual(out, { ok: true, job: { id: 1 }, platform: "upwork" });
  assert.equal(sent.url, "http://api");
  assert.equal(sent.payload.url, tab.url);
  assert.equal(sent.payload.platform, "upwork");
});

test("refuses unsupported pages without injecting", async () => {
  const out = await captureTab(
    { id: 1, url: "https://example.com" },
    {
      loadSettings: settings,
      executeScript: async () => assert.fail("should not inject"),
    },
  );
  assert.equal(out.ok, false);
});

test("reports empty pages and api errors", async () => {
  const empty = await captureTab(tab, {
    loadSettings: settings,
    executeScript: async () => [{ result: { title: null, raw_text: "" } }],
  });
  assert.match(empty.error, /No job text/);

  const failed = await captureTab(tab, {
    loadSettings: settings,
    executeScript: async () => [{ result: page }],
    sendJob: async () => ({ ok: false, error: "boom" }),
  });
  assert.deepEqual(failed, { ok: false, error: "boom" });
});
