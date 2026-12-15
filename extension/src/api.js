/**
 * POSTs a captured job to the GigPilot API.
 * Returns { ok, status, job?, error? } and never throws on network errors.
 */
export async function sendJob(apiUrl, payload, fetchImpl = fetch) {
  let res;
  try {
    res = await fetchImpl(`${apiUrl}/jobs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  } catch {
    return { ok: false, status: 0, error: `Cannot reach GigPilot at ${apiUrl}` };
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
      else if (Array.isArray(body.detail)) detail = body.detail.map((d) => d.msg).join("; ");
    } catch {
      // keep the generic message
    }
    return { ok: false, status: res.status, error: detail };
  }
  return { ok: true, status: res.status, job: await res.json() };
}
