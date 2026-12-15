import assert from "node:assert/strict";
import { test } from "node:test";

import { sendJob } from "../src/api.js";

const reply = (status, body) => async () => ({
  ok: status < 400,
  status,
  json: async () => body,
});

test("posts json to /jobs and returns the job", async () => {
  let seen;
  const fetchImpl = async (url, init) => {
    seen = { url, init };
    return { ok: true, status: 201, json: async () => ({ id: 7 }) };
  };
  const out = await sendJob("http://x", { raw_text: "hi" }, fetchImpl);
  assert.equal(seen.url, "http://x/jobs");
  assert.equal(seen.init.method, "POST");
  assert.deepEqual(JSON.parse(seen.init.body), { raw_text: "hi" });
  assert.deepEqual(out, { ok: true, status: 201, job: { id: 7 } });
});

test("surfaces string and validation errors", async () => {
  const a = await sendJob("http://x", {}, reply(400, { detail: "bad" }));
  assert.equal(a.error, "bad");
  const b = await sendJob("http://x", {}, reply(422, { detail: [{ msg: "too short" }] }));
  assert.equal(b.error, "too short");
});

test("reports network failures without throwing", async () => {
  const out = await sendJob("http://x", {}, async () => {
    throw new TypeError("fetch failed");
  });
  assert.equal(out.ok, false);
  assert.equal(out.status, 0);
  assert.match(out.error, /Cannot reach/);
});
