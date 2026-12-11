# Lab 09 H1: Simulated failed release

**Owner:** Lê Trọng Đại Nghĩa

**Exercise:** [Draft PR #62](https://github.com/CS252-Group02/assistant_core_lab/pull/62), based on the [Lab 09 integration PR #61](https://github.com/CS252-Group02/assistant_core_lab/pull/61).

| Question | Observed result |
| --- | --- |
| Which job failed? At which step? | The `test` job failed at **Lint** on commit [`61ae282`](https://github.com/CS252-Group02/assistant_core_lab/commit/61ae282ddcce9214dec67461b7d3a08f880088e8). |
| What was the key error? | ``lab09_h1_lint_probe.py:1:8: F401 [*] `functools` imported but unused``. Ruff exited with code 1. |
| Did the Docker job run? | GitHub marked `docker` as **skipped** because the job declares `needs: test` and `test` failed. |
| Could this change merge with branch protection enabled? | A required `test` check would block the failing change. The exercise targeted a draft PR on an integration branch without branch protection, so the run demonstrates the workflow dependency. |
| How was it fixed? | Commit [`94b806d`](https://github.com/CS252-Group02/assistant_core_lab/commit/94b806d91102572de4fd1a29466ed91e23ebba4c) removed the temporary probe file. |

## GitHub Actions evidence

- [Red run](https://github.com/CS252-Group02/assistant_core_lab/actions/runs/48813166215) and [screenshot](evidence/h1-red.png).
- [Green run after the fix](https://github.com/CS252-Group02/assistant_core_lab/actions/runs/48813682939) and [screenshot](evidence/h1-green.png). Both `test` and `docker` passed. The Docker job built both images and smoke-tested the API.

## AI use

Codex prepared the probe and its removal, opened the draft PRs, checked the
Actions results, and recorded the evidence.
