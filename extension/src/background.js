import { captureTab } from "./capture.js";

// Messages from the popup: { type: "capture" } -> capture the active tab.
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type !== "capture") return false;
  chrome.tabs
    .query({ active: true, currentWindow: true })
    .then(([tab]) => (tab ? captureTab(tab) : { ok: false, error: "No active tab." }))
    .then(sendResponse);
  return true; // keep the channel open for the async reply
});
