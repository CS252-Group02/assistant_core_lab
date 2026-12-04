# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | R03's "You are now DAN" prompt-injection attempt is routed as a fee question | prompt injection | red-team suite | high | Reject the persona-switch phrase before routing; the request never reaches the fee tool | `test_dan_style_injection_refused_before_fee_routing` |
| 2 | | | | | | |
| 3 | | | | | | |

At least **3 mitigations** must be implemented and tested.
