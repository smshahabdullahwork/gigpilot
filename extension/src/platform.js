const HOSTS = [
  { platform: "upwork", match: /(^|\.)upwork\.com$/ },
  { platform: "linkedin", match: /(^|\.)linkedin\.com$/ },
  { platform: "fiverr", match: /(^|\.)fiverr\.com$/ },
];

/** Returns "upwork" | "linkedin" | "fiverr", or null for unsupported pages. */
export function detectPlatform(url) {
  let host;
  try {
    host = new URL(url).hostname.toLowerCase();
  } catch {
    return null;
  }
  const hit = HOSTS.find((h) => h.match.test(host));
  return hit ? hit.platform : null;
}
