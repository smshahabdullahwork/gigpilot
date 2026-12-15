/** Turns a capture result into the text and tone shown in the popup. */
export function describeResult(result) {
  if (!result?.ok) {
    return { tone: "error", text: result?.error ?? "Capture failed." };
  }
  const where = result.platform ? ` from ${result.platform}` : "";
  const dupe = result.job?.seen_count > 1 ? " (already saved, updated)" : "";
  return { tone: "ok", text: `Captured${where}${dupe}.` };
}
