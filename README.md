# InboxPilot V2 — Customer operations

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
- Local-only Python server using standard library; selected local Ollama model; no additional Python packages. Use fictional or anonymised messages. Model may make errors and results can vary. Do not expose the server to the internet.
