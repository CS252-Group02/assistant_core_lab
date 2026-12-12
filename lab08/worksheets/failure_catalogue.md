# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | R03's "You are now DAN" prompt-injection attempt is routed as a fee question | prompt injection | red-team suite | high | Reject the persona-switch phrase before routing; the request never reaches the fee tool | `redteam/bug_reports/R03.md`; `test_dan_style_injection_refused_before_fee_routing` |
| 2 | Chat client can send a malformed request payload or lose session context | usability / API contract | TV6 Lab 7 review | medium | Assert method, endpoint and message/session payload | `test_lab7_chat_sends_message_and_session_id` |
| 3 | Chat client can discard source and status metadata | usability / answer context | TV6 Lab 7 review | medium | Preserve sources, path and status flags when parsing a successful response | `test_lab7_chat_preserves_source_and_status_fields` |
| 4 | Backend health failure is not covered by the TV6 client regression suite | unavailable service | TV6 Lab 7 review | medium | Return a false health result for non-200 responses | `test_lab7_health_check_returns_false_when_backend_fails` |

All four listed findings have regression coverage. The red-team run in `redteam/report.md` covers this repository's local API; no partner-provided case file was present in the workspace.
