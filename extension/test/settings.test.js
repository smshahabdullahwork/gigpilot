import assert from "node:assert/strict";
import { test } from "node:test";

import { DEFAULT_API_URL, loadSettings, normalizeApiUrl, saveSettings } from "../src/settings.js";

function memoryStorage(initial = {}) {
  const data = { ...initial };
  return {
    data,
    get: async (defaults) => ({ ...defaults, ...data }),
    set: async (values) => Object.assign(data, values),
  };
}

test("normalizes trailing slashes and blanks", () => {
  assert.equal(normalizeApiUrl("http://localhost:9000///"), "http://localhost:9000");
  assert.equal(normalizeApiUrl("   "), DEFAULT_API_URL);
});

test("rejects non-http urls", () => {
  assert.equal(normalizeApiUrl("ftp://x.com"), null);
  assert.equal(normalizeApiUrl("nonsense"), null);
});

test("load returns defaults and saved values", async () => {
  assert.deepEqual(await loadSettings(memoryStorage()), { apiUrl: DEFAULT_API_URL });
  const s = memoryStorage({ apiUrl: "http://127.0.0.1:8001" });
  assert.deepEqual(await loadSettings(s), { apiUrl: "http://127.0.0.1:8001" });
});

test("save stores valid urls only", async () => {
  const s = memoryStorage();
  assert.equal(await saveSettings({ apiUrl: "http://localhost:8000/" }, s), true);
  assert.equal(s.data.apiUrl, "http://localhost:8000");
  assert.equal(await saveSettings({ apiUrl: "bad" }, s), false);
  assert.equal(s.data.apiUrl, "http://localhost:8000");
});
