import { sendJob } from "./api.js";
import { extractJob } from "./extract.js";
import { detectPlatform } from "./platform.js";
import { loadSettings } from "./settings.js";

/**
 * Captures the job on the given tab and sends it to the API.
 * `deps` lets tests swap out chrome.scripting, settings and fetch.
 */
export async function captureTab(tab, deps = {}) {
  const run = deps.executeScript ?? ((opts) => chrome.scripting.executeScript(opts));
  const settings = await (deps.loadSettings ?? loadSettings)();
  const send = deps.sendJob ?? sendJob;

  const platform = detectPlatform(tab.url);
  if (!platform) {
    return { ok: false, error: "Open an Upwork, LinkedIn or Fiverr job page first." };
  }

  let injected;
  try {
    injected = await run({
      target: { tabId: tab.id },
      func: extractJob,
      args: [platform],
    });
  } catch {
    return { ok: false, error: "Could not read this page." };
  }
  const page = injected?.[0]?.result;
  if (!page?.raw_text) return { ok: false, error: "No job text found on this page." };

  const result = await send(settings.apiUrl, { ...page, url: tab.url, platform });
  if (!result.ok) return { ok: false, error: result.error };
  return { ok: true, job: result.job, platform };
}
