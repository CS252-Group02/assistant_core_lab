# BUG-7 — Spelled-out retake credits were omitted from tuition

| Field | Value |
| --- | --- |
| Owner | TV4 (`nghiale29-coder`) |
| Category | Wrong answer |
| Severity | Major |
| Component | `parse_credits` in `src/assistant_core/tools.py` |
| Mitigation | #1 |

## Reproduction and expected result

Send `POST /v1/chat` with `{"message": "tuition for 18 credits and two retakes"}`.
Before the fix, the service returned `Your tuition is 8,100,000 VND.`.
The correct total is `9,450,000 VND` (18 × 450,000 + 2 × 450,000 × 1.5).

## Behavior selected for review

Support a retake count written as a single English word from `one` through `ten`,
case-insensitively, before `retake` or `retakes`. Keep support for numeric counts.
Regular credits still use digits. The lab's alternative is to ask the user for a
numeric retake count. TV4 selected word support so the original question gets
the correct quote immediately. This choice is ready for team review.

The previous parser only matched digits before `retake`, so it treated `two`
as an omitted retake count. The fix recognizes the word count and removes the
matched retake phrase before looking for the regular credit count.

## Verification

- `test_retake_number_as_word` failed for all three cases on the original parser
  and passed after the fix. It checks the exact fee, including the lowercase
  plural, an uppercase count before the regular credits, and the upper endpoint
  of the supported range.
- `python -m pytest -q tests/test_my_regressions.py tests/test_tools.py tests/test_service.py tests/test_rag.py`
  passed all 44 tests. Ruff passed for the changed Python files.
- In-process `POST /v1/chat` checks with a temporary in-memory database returned
  200 and `9,450,000 VND` for both `two retakes` and `2 retakes`. With only
  `two retakes`, the API asked `How many credits?`.
- The broader regression run excluding `tests/test_security.py` reported 184
  passes and one failure in the Lab 5 test
  `test_migrations_are_repeatable_and_preserve_data`. The same `TypeError` was
  reproduced on the unmodified Lab 08 setup commit `0c245a1`.

## Failure catalogue handoff for TV7

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `two retakes` was ignored when quoting tuition | Wrong answer | Lab 08 tutorial, reproduced by TV4 | Major | Recognize English retake counts `one` through `ten` in `parse_credits` | `test_retake_number_as_word` in `tests/test_my_regressions.py` |
