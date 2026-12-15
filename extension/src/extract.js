const SELECTORS = {
  upwork: {
    title: ["h1", '[data-test="job-title"]'],
    body: ['[data-test="Description"]', '[data-test="job-details"]', "main"],
  },
  linkedin: {
    title: [".job-details-jobs-unified-top-card__job-title", "h1"],
    body: [".jobs-description__content", ".jobs-search__job-details--container", "main"],
  },
  fiverr: {
    title: ["h1"],
    body: [".request-description", "[class*='description']", "main"],
  },
};

const MAX_TEXT = 50_000;

function textOf(el) {
  if (!el) return "";
  return (el.innerText ?? el.textContent ?? "").replace(/\s+\n/g, "\n").trim();
}

function firstText(doc, selectors) {
  for (const sel of selectors) {
    const text = textOf(doc.querySelector(sel));
    if (text) return text;
  }
  return "";
}

/** Pulls the job title and body text from a loaded page. */
export function extractJob(doc, platform) {
  const sel = SELECTORS[platform] ?? { title: ["h1"], body: ["main"] };
  const title = firstText(doc, sel.title).split("\n")[0].slice(0, 300);
  const text = (firstText(doc, sel.body) || textOf(doc.body)).slice(0, MAX_TEXT);
  return { title: title || null, raw_text: text };
}
