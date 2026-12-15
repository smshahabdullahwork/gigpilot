import { describeResult } from "../src/messages.js";

const button = document.getElementById("capture");
const status = document.getElementById("status");

button.addEventListener("click", async () => {
  button.disabled = true;
  status.className = "";
  status.textContent = "Capturing...";
  const result = await chrome.runtime.sendMessage({ type: "capture" });
  const { tone, text } = describeResult(result);
  status.className = tone;
  status.textContent = text;
  button.disabled = false;
});

document.getElementById("options").addEventListener("click", (event) => {
  event.preventDefault();
  chrome.runtime.openOptionsPage();
});
