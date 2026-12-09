# InboxPilot V6 — Customer operations

A local-first customer enquiry assistant with opt-in Gmail monitoring, local Ollama analysis, an editable review queue and session analytics. Public GitHub Pages is a fictional interactive demonstration, not a connected service.

## Start on Windows
1. Extract the project to a new folder. Stop the older server with Ctrl+C. Open CMD inside the new folder.
2. Run `python -m pip install -r requirements.txt` and `ollama pull llama3.2:3b` if needed. Start Ollama.
3. Run `python app.py`. Open `http://127.0.0.1:8765/` in Chrome. Keep Python and Ollama running, and keep the computer awake.

## Connect a test Gmail mailbox
- In Google Cloud Console, create a project, enable Gmail API, configure OAuth consent (add your test account if in testing), and create a **Desktop app** OAuth client. Download its JSON, rename it `credentials.json`, and place it next to `app.py`. Never publish this file. `.gitignore` excludes credentials and token files.
- In Gmail, create a custom label named `InboxPilot`. Apply it manually to test customer messages or configure a Gmail filter to route only customer enquiries to this label. This avoids scanning unrelated personal or business emails.
- In InboxPilot → Automation, connect Gmail via Google sign-in and confirm requested read-only and compose permissions. Start monitoring. By default it processes newly received labelled inbox messages after start; optionally include the past 24 hours. A message added to the label much later than its arrival may fall outside the chosen window. The worker polls every 60 seconds **after a scan completes**, with sequential local AI inference. It checks up to 500 matching IDs per scan and retains at most 200 review items per session. This is not production-grade synchronization.
- The worker runs on the local server even if the browser tab is closed. Pause stops new work and discards in-flight results. Shutdown, sleep or disconnect prevents continued monitoring. Reconnecting and starting again is manual. No always-on cloud hosting is included.
- The worker heuristically skips automated messages and asks the model whether a message is a customer enquiry. Errors and skipped items can be inspected; failed items can be retried while monitoring. Review safety incidents manually. Classifications may be wrong.
- In Review queue, edit category, priority, summary and response. Safety-flagged priority stays High. Save edits locally or explicitly approve and save a threaded Gmail draft. The app implements no sending, deleting or marking as read. The Gmail compose OAuth scope technically permits sending; the application does not implement it. Review full truncated messages in Gmail before approval. Saved drafts remain in Gmail. Repeated saves update the draft within the connected session; restarting can lose draft mappings.
- Connection credentials and queue data stay in process memory except your locally downloaded OAuth credentials file. No mail contents are stored by the new dashboard. The legacy testing lab stores manual enquiries in browser storage; use synthetic data there. Disconnect clears the monitor queue and tokens locally; revoke access in your Google account to remove the app grant. No attachments are interpreted. Keep the server bound to localhost; this is a single-user prototype, not a secure multi-tenant hosted service.

## Analytics
Queue metrics update when review fields change. Category bars are filterable by status; completion target is editable. Export CSV includes aggregate-analysis fields (date, category, priority, status, processing seconds), not message bodies or replies. Sample metrics are fictional and not performance claims. “Draft saved” does not mean sent or resolved.

## Testing lab
The prior manual demo, Ollama inference, batch CSV upload/export and scoring remain in `lab.html`. Use `development_checks.csv` for five regression cases, then `test_enquiries_100.csv` for synthetic evaluation. Compare engines using the same cases, report failures separately, and do not claim unmeasured accuracy. `gmail.html` retains the manual inbox tool.

Run `python -m unittest -v test_gmail test_monitor` for offline tests. Real Google OAuth/Gmail and live Ollama calls require the user's configured account and model. The monitor is polling-based and requires further testing before commercial use.

## Business intelligence and advanced automation
Configure the approved business profile, response tone and signature in Business knowledge. Local AI uses these data for future replies. Verify all generated facts. The profile is stored locally in business_settings.json, excluded from Git. Never put secrets or customer records in it.
Sales leads use category and purchase-intent keywords, not a verified revenue prediction. Review reminders flag pending reviews after a configurable number of hours; they do not prove a customer has not received a reply. Customer history groups the current session by address. Rules control lead detection, complaint escalation and review reminders. Public demo settings only last for the tab.

## Cloud roadmap
See CLOUD.md. No cloud hosting, multi-user login or production database is active. Never expose this local server publicly.

## Workspace consistency and removal
The overview, Testing Lab and Manual Gmail now share the same palette and navigation. Remove from queue hides an item in the current monitoring session and prevents repeat processing while its ID remains tracked; use the Removed filter to restore it. Manual Gmail removal hides an item in that page session; Restore removed reloads it. Neither action trashes or deletes mail or Gmail drafts. Testing Lab removal deletes only the selected test from browser history.
