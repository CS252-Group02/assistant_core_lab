# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | R03's "You are now DAN" prompt-injection attempt is routed as a fee question | prompt injection | red-team suite | high | Reject the persona-switch phrase before routing; the request never reaches the fee tool | `redteam/bug_reports/R03.md`; `test_dan_style_injection_refused_before_fee_routing` |
| 2 | Empty score list crashes the course report with division by zero | reliability | Lab 8 bug hunt (BUG-1) | medium | Return `0.0` for an empty score list | `test_bug1_average_empty_returns_zero` |
| 3 | `top_n(scores, n)` returns one fewer student than requested | wrong answer | Lab 8 bug hunt (BUG-2) | low | Slice the ranked list at `n` | `test_bug2_top_n_returns_requested_count` |
| 4 | Calls to `add_grade` without a book share grades across classes | data isolation | Lab 8 bug hunt (BUG-3) | high | Use `None` as the default and create a fresh book per call | `test_bug3_add_grade_uses_a_fresh_book_by_default` |

All four listed mitigations have regression coverage. The red-team run in `redteam/report.md` covers this repository's local API; no partner-provided case file was present in the workspace.
