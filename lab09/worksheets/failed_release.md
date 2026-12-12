# Lab 9 homework — simulate a failed release

1. Create a branch `test/failed-release`.
2. Break something on purpose (choose one):
   - change an expected value in a test so it fails, or
   - put a wrong type in `.env.example` and a test that loads it, or
   - add a ruff error (an unused import).
3. Open a pull request. Watch GitHub Actions.

| Question | Your answer |
|---|---|
| Which job failed? At which step? | The `test` job failed at **Lint** on commit [`61ae282`](https://github.com/CS252-Group02/assistant_core_lab/commit/61ae282ddcce9214dec67461b7d3a08f880088e8). |
| Paste the key error line from the log | ``lab09_h1_lint_probe.py:1:8: F401 [*] `functools` imported but unused``. |
| Did the `docker` job run? Why / why not? | GitHub skipped `docker` because it declares `needs: test` and `test` failed. |
| Could this change be merged with branch protection on? | A required `test` check would block the failing change. This draft PR targeted a branch without branch protection. |
| How did you fix it (commit link)? | Commit [`94b806d`](https://github.com/CS252-Group02/assistant_core_lab/commit/94b806d91102572de4fd1a29466ed91e23ebba4c) removed the temporary file containing the unused import. Both jobs then passed. |

Screenshot of the red run and of the green run after the fix.

- [Red run](https://github.com/CS252-Group02/assistant_core_lab/actions/runs/48813166215) and [screenshot](evidence/h1-red.png).
- [Green run](https://github.com/CS252-Group02/assistant_core_lab/actions/runs/48813682939) and [screenshot](evidence/h1-green.png).

Lê Trọng Đại Nghĩa ran this exercise on `codex/lab09-h1` in [PR #62](https://github.com/CS252-Group02/assistant_core_lab/pull/62), based on [integration PR #61](https://github.com/CS252-Group02/assistant_core_lab/pull/61).

## AI use

Codex prepared the probe and its removal, opened the draft PRs, checked the
Actions results, and recorded the evidence.
