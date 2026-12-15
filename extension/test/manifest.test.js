import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";

const root = new URL("../", import.meta.url);
const manifest = JSON.parse(readFileSync(new URL("manifest.json", root), "utf8"));

test("is a manifest v3 extension", () => {
  assert.equal(manifest.manifest_version, 3);
});

test("every referenced file exists", () => {
  const files = [
    manifest.action.default_popup,
    manifest.options_page,
    manifest.background.service_worker,
  ];
  for (const f of files) assert.ok(existsSync(new URL(f, root)), `${f} is missing`);
});

test("only asks for the local api and basic permissions", () => {
  assert.ok(manifest.host_permissions.every((h) => /^http:\/\/(localhost|127\.0\.0\.1)/.test(h)));
  assert.deepEqual([...manifest.permissions].sort(), ["activeTab", "scripting", "storage"]);
});
