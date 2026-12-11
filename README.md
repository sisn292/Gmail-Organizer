# Gmail Organizer — browser edition (V0.1)
Public-facing name: **Inbox Organizer for Gmail**. Independent extension, not affiliated with Google. This branch adds a standalone Manifest V3 extension alongside the original InboxPilot V6 files. The new workflow replaces Python and Ollama for organization, not the older AI reply generator.

## Try it
Download this branch ZIP, extract, open chrome://extensions, enable Developer mode and click Load unpacked. Select the **extension** folder containing manifest.json. Click the extension toolbar icon to open the dashboard. Fictional demo works without any server, Python, npm or Ollama.

## Real Gmail: one-time developer configuration
1. Load the extension and note the extension ID. For a stable ID see Chrome's OAuth guide and add the public manifest key when appropriate.
2. In Google Cloud Console enable Gmail API, configure consent screen and add your account as a test user.
3. Create a Chrome Extension OAuth client bound to your extension ID. Replace the placeholder public client ID in extension/manifest.json. Never include a client secret or token. Reload.
4. Click Connect Gmail, review consent, check the displayed account, then scan. Use a test mailbox first. Review and confirm labels.
5. For public distribution configure the final store extension ID, complete required Google OAuth verification, and separately submit for Chrome Web Store review. Gmail modify is restricted and technically authorizes more than the extension implements.

## Features and limitations
- Up to 500 inbox messages per scan, pagination and five parallel metadata requests; fetch failures reported. No full bodies or attachments requested.
- Local keyword/sender classification, priority flags, editable categories, session-only custom rules, search, counts and selections.
- Explicit confirmation with account and counts. Creates/reuses namespaced Gmail labels, adds them in batches. No archive, delete, send, mark read, or remove-label operation. No automatic background scans, undo or AI reply generation in this edition.
- No external AI, own server, analytics or persisted mail data. Email metadata and rules live in dashboard memory; Chrome manages authorization. Disconnect clears local state and cached token; revoke the grant in Google Account settings.
- Heuristic predictions can be wrong. Live Gmail and actual Chrome browser testing still needed. Offline tests: optional for developers, run node extension/test.mjs.
- Original project docs and legacy functions remain on main. This is a development branch, not an approved release.

## Research
Feature research, independent implementation, no third-party source copied:
- https://github.com/mintoleda/InboxOrganizer — classification and labels
- https://github.com/tuladhar/gmail-labels-as-tabs — category navigation
- https://github.com/KirtanUgreja/jev-mail — local extension architecture and review
- https://developer.chrome.com/docs/extensions/reference/api/identity
- https://developer.chrome.com/docs/extensions/reference/manifest/oauth2
- https://developers.google.com/workspace/gmail/api/auth/scopes
- https://developers.google.com/workspace/gmail/api/guides/labels
- https://about.google/brand-resource-center/guidance/
