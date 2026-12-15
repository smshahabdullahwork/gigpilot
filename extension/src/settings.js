export const DEFAULT_API_URL = "http://localhost:8000";

/** Trims the value and strips trailing slashes; falls back to the default. */
export function normalizeApiUrl(value) {
  const trimmed = (value ?? "").trim().replace(/\/+$/, "");
  if (!trimmed) return DEFAULT_API_URL;
  try {
    const u = new URL(trimmed);
    if (u.protocol !== "http:" && u.protocol !== "https:") return null;
  } catch {
    return null;
  }
  return trimmed;
}

export async function loadSettings(storage = chrome.storage.sync) {
  const { apiUrl } = await storage.get({ apiUrl: DEFAULT_API_URL });
  return { apiUrl: normalizeApiUrl(apiUrl) ?? DEFAULT_API_URL };
}

/** Saves the api url; returns false when it is not a valid http(s) url. */
export async function saveSettings(settings, storage = chrome.storage.sync) {
  const apiUrl = normalizeApiUrl(settings.apiUrl);
  if (apiUrl === null) return false;
  await storage.set({ apiUrl });
  return true;
}
