# Gmail Organizer V0.1.1 — Chrome-ready package
## Install
Download this branch ZIP, right-click it and choose Extract All. Open chrome://extensions, enable Developer mode, click Load unpacked and select the extracted folder directly containing manifest.json. Pin the extension and click its icon to open the dashboard. No Python, Ollama, npm or server required. The original project remains on main.
## Connect Gmail
The demo needs no OAuth credentials. Real Gmail access requires one-time developer setup: enable Gmail API in Google Cloud, configure OAuth consent and add a test user; create a Chrome Extension OAuth client bound to the installed extension ID; add the oauth2 object from oauth2-example.json to manifest.json with the issued public client ID instead of the placeholder; reload and connect. Do not embed a client secret. For public distribution use a stable extension ID and complete applicable restricted-scope OAuth verification and Chrome Web Store review. Only explicitly approved labels are applied; no sending, deletion, archiving or marking read. No external AI or own server. Email data and rules remain in the dashboard session.
## Checks
Manifest JSON, entry-point paths, module syntax and 11 offline classifier/planning assertions checked. Chrome installation and live Gmail not tested in this environment. Optional developer test: node test.mjs.
Official instructions: https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world and https://developer.chrome.com/docs/extensions/how-to/integrate/oauth
