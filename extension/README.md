# Extension

Chrome MV3 extension that captures the job post you are viewing and sends it to your local GigPilot API. It only reads the page you are on after you click, so there is no crawling.

## Install

1. Open `chrome://extensions` and enable developer mode.
2. Choose **Load unpacked** and select this `extension/` folder.
3. Start the API (`uv run uvicorn app.main:app` in `backend/`).
4. Open an Upwork, LinkedIn or Fiverr job page, click the GigPilot icon, then **Capture job**.

The API URL defaults to `http://localhost:8000`. Change it on the options page (right-click the icon, **Options**). The manifest only grants access to localhost, so a remote API needs `host_permissions` edited.

## Layout

- `src/platform.js` detects the platform from the tab URL.
- `src/extract.js` reads the title and text in the page (injected with `chrome.scripting`).
- `src/capture.js` ties extraction to `POST /jobs` via `src/api.js`.
- `src/settings.js` stores the API URL in `chrome.storage.sync`.
- `popup/` and `options/` are the UI.

## Tests

`npm test` (Node 20+, no dependencies) runs the unit tests with fakes for `chrome` and `fetch`. Page selectors for each site can drift, so the extractor falls back to the whole page text.
