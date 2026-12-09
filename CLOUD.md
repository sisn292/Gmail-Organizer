# V7 cloud platform — implementation plan, not a deployed service

GitHub Pages remains a static demo. The current backend is single-user and local-only. Do not publish its port on the internet.

Target: managed HTTPS web app plus worker, PostgreSQL, managed authentication, encrypted Google refresh tokens, and a cloud model endpoint. Build organisation memberships and enforce tenant ownership at every API and database access; test cross-account isolation. Use verified Gmail web OAuth with state/PKCE and explicit consent. Keep credentials server-side, support revocation and deletion. Persist per-tenant Gmail checkpoints and deduplicated work items, retry with backoff, handle quotas and restarts, and save approved drafts idempotently. Separate draft saved from sent/answered based on actual Gmail evidence. Require human review, prompt-injection protections, redacted logs, retention/deletion controls, backups, recovery tests and cost monitoring.

Before launch: choose hosting provider and budget; implement/auth-test tenant isolation, OAuth, secure storage and durable background worker; test real Gmail with consent; pilot with businesses; measure reliability and cost. No paid infrastructure has been provisioned and 24/7 operation is not promised.
