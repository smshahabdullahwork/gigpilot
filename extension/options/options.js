import { loadSettings, saveSettings } from "../src/settings.js";

const input = document.getElementById("apiUrl");
const status = document.getElementById("status");

loadSettings().then(({ apiUrl }) => {
  input.value = apiUrl;
});

document.getElementById("save").addEventListener("click", async () => {
  const saved = await saveSettings({ apiUrl: input.value });
  status.textContent = saved ? "Saved." : "Enter a valid http(s) URL.";
});
