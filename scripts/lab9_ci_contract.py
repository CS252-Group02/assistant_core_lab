"""Checks that the GitHub Actions workflow keeps the Lab 09 CI contract."""

from __future__ import annotations

from typing import NamedTuple

import yaml


class CheckResult(NamedTuple):
    label: str
    passed: bool
    hint: str = ""


def _run_text(job: dict) -> str:
    return "\n".join(str(step.get("run", "")) for step in job.get("steps", []))


def validate_ci_workflow(text: str) -> list[CheckResult]:
    """Return contract checks for the supplied GitHub Actions YAML text."""
    try:
        workflow = yaml.load(text, Loader=yaml.BaseLoader) or {}
    except yaml.YAMLError as exc:
        return [CheckResult("CI workflow is valid YAML", False, str(exc))]

    triggers = workflow.get("on", {})
    permissions = workflow.get("permissions", {})
    return [
        CheckResult("CI workflow is valid YAML", True),
        CheckResult(
            "CI runs on pull requests",
            isinstance(triggers, dict) and "pull_request" in triggers,
            "add pull_request under on",
        ),
        CheckResult(
            "CI runs on pushes to main",
            isinstance(triggers, dict)
            and "main" in triggers.get("push", {}).get("branches", []),
            "add main under on.push.branches",
        ),
        CheckResult(
            "CI permissions are read-only",
            permissions.get("contents") == "read",
            "set permissions.contents to read",
        ),
    ]
