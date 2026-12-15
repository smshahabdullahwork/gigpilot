/**
 * Pulls the job title and body text from a loaded page.
 *
 * Everything lives inside the function body because chrome.scripting
 * serialises it into the page, where module scope does not exist.
 */
export function extractJob(platform, doc = document) {
  const selectors = {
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
  const maxText = 50000;

  const textOf = (el) => {
    if (!el) return "";
    return (el.innerText ?? el.textContent ?? "").replace(/\s+\n/g, "\n").trim();
  };
  const firstText = (list) => {
    for (const sel of list) {
      const text = textOf(doc.querySelector(sel));
      if (text) return text;
    }
    return "";
  };

  const sel = selectors[platform] ?? { title: ["h1"], body: ["main"] };
  const title = firstText(sel.title).split("\n")[0].slice(0, 300);
  const text = (firstText(sel.body) || textOf(doc.body)).slice(0, maxText);
  return { title: title || null, raw_text: text };
}
