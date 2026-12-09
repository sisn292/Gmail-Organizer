# InboxPilot V3 — Customer operations

Professional interface refresh; core V2 features and test datasets retained.

## Start on Windows
Stop the old server using Ctrl+C in its Command Prompt. Extract this ZIP into a new folder. Open that folder, press Ctrl+L, type cmd, press Enter, then run `python app.py`. Keep the window open. Paste `http://127.0.0.1:8765/` into Chrome. Select Local AI and model `llama3.2:3b`. No new installation is required if Python and Ollama already work.

## Evaluate the system
1. Scroll to Batch testing & model evaluation. Select development_checks.csv. Select First 5 and Run batch. These are the same five examples used to identify V1 mistakes; do not call them an independent benchmark.
2. Export the results. Confirm the smoking charger reply explicitly advises stopping use and escalation. Human safety review remains necessary.
3. Select test_enquiries_100.csv. Run First 5 first to check the workflow, then Up to 100. Each request runs sequentially and may take substantial time on a CPU. Stop after current is available. Keep the server and browser open. Export results before refreshing the page.
4. Review expected labels (synthetic, subjective) and the generated replies. Measure category/priority accuracy on successfully processed labelled cases, and report failure count separately. The export includes raw AI and final predictions, safety flags, replies and end-to-end elapsed seconds. The 100 cases are a new synthetic set, not a representative real-world dataset. Do not claim measured results until you run it. Do not compare the 5-case V1 baseline directly with the 100-case V2 result; run the same cases for a fair comparison.

## Changes
- Explicit category definitions, low-temperature structured JSON output and instructions against fabricated claims.
- Simple keyword-based safety override (not an exhaustive detector; can flag harmless mentions), applied after model response. Replies always require human review. No emails are sent.
- Human category/priority edits, separate V2 browser history, CSV batch import/export and scoring. V1 history is not deleted, but is not imported into V2.
- Server ignores query strings when routing, fixing the earlier 404.
- Local-only Python server with Ollama; Gmail integration requires the packages listed below. Use fictional or anonymised messages. Model may make errors and results can vary. Do not expose the server to the internet.

## V3 — Gmail integration (local testing)

The main dashboard and batch evaluation remain intact. The new Gmail workspace reads up to 20 recent inbox messages, imports selected message bodies, supports batch analysis of the first five using Ollama, and saves reviewed replies as threaded Gmail drafts. No automatic sending, deleting, marking as read, background monitoring or label changes. Emails and OAuth tokens in this workspace are held in process/browser memory, not persisted by the app; Google retains saved drafts. Attachments are not analysed. Large emails are truncated at 10,000 characters. No production security review has been performed.

### First-time Google setup
1. Go to https://console.cloud.google.com/ and create a project, e.g. InboxPilot Test.
2. Enable Gmail API: https://console.cloud.google.com/apis/library/gmail.googleapis.com
3. Under Google Auth Platform, configure Branding and Audience. Use External / Testing for your own Gmail test account, and add that email under Test users. Add the Gmail read-only and compose scopes under Data Access if requested. Personal mode may be available for a single-user project. Follow Google's official instructions: https://developers.google.com/workspace/gmail/api/quickstart/python
4. Under Clients, create an OAuth client with application type Desktop app. Download its JSON, rename it to credentials.json, and put it next to app.py. Never commit it or share it. The file is ignored by Git.
5. Open CMD inside this folder and run `python -m pip install -r requirements.txt`. Start with `python app.py` (close the previous server first). Keep Ollama running.
6. Open http://127.0.0.1:8765/gmail.html in your browser, click Connect Gmail, choose the test account and grant permissions in Google's browser window. The app requests gmail.readonly and gmail.compose. The compose scope permits sending at Google's API level; this application implements no send operation. The auth session expires on restart; sign in again as needed. To revoke authorization entirely, remove the app from your Google Account's third-party connections.
7. Load inbox, choose a test message, analyse, edit and review the response, then tick approval and click Save Gmail draft. Verify the draft in Gmail. Use a dedicated test mailbox with non-sensitive messages before using real data.

Public GitHub Pages can serve only the demo; it cannot connect to your Gmail or run your Ollama model. Publishing a multi-user Gmail product requires Google's applicable restricted-scope verification, secure infrastructure, privacy controls and further testing. This is a local prototype.

### Developer checks
`python -m unittest -v test_gmail.py` runs offline tests of message parsing, reply threading and mocked Gmail operations. Real Google OAuth and Gmail API calls require a configured account and are not covered by these tests.
