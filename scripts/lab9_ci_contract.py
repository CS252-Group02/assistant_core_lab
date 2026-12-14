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
    test_job = workflow.get("jobs", {}).get("test", {})
    docker_job = workflow.get("jobs", {}).get("docker", {})
    test_run = _run_text(test_job)
    docker_run = _run_text(docker_job)
    test_env = test_job.get("env", {})
    setup_python = any(
        step.get("uses", "").startswith("actions/setup-python@")
        and step.get("with", {}).get("python-version") == "3.12"
        for step in test_job.get("steps", [])
    )
    needs = docker_job.get("needs", [])
    docker_needs_test = "test" in (needs if isinstance(needs, list) else [needs])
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
        CheckResult(
            "test job uses Python 3.12",
            setup_python,
            "configure actions/setup-python with python-version 3.12",
        ),
        CheckResult(
            "test job installs application and UI/test dependencies",
            "pip install -r requirements.txt" in test_run
            and "-r requirements-ui.txt" in test_run
            and "pip install -e ." in test_run,
            "install requirements.txt, requirements-ui.txt, and the project",
        ),
        CheckResult(
            "test job uses the offline LLM stub",
            test_env.get("LLM_PROVIDER") == "stub",
            "set test job env LLM_PROVIDER to stub",
        ),
        CheckResult(
            "CI does not require a live LLM API key",
            "secrets.LLM_API_KEY" not in text,
            "do not inject a live LLM key into standard CI",
        ),
        CheckResult("CI runs Ruff", "ruff check ." in test_run, "run ruff check . in the test job"),
        CheckResult("CI runs pytest", "pytest -q" in test_run, "run pytest -q in the test job"),
        CheckResult(
            "CI runs the Lab 08 red-team suite",
            "python redteam/run_redteam.py" in test_run,
            "run python redteam/run_redteam.py in the test job",
        ),
        CheckResult(
            "CI runs the offline evaluation",
            "python eval/compare_paths.py" in test_run,
            "run python eval/compare_paths.py in the test job",
        ),
        CheckResult("Docker job waits for tests", docker_needs_test, "set docker.needs to test"),
        CheckResult(
            "CI builds the API image with the commit SHA tag",
            "docker build -t study-assistant-api:${{ github.sha }} ." in docker_run,
            "tag the API image with github.sha",
        ),
        CheckResult(
            "CI builds the UI image with the commit SHA tag",
            "docker build -f Dockerfile.ui -t study-assistant-ui:${{ github.sha }} ." in docker_run,
            "tag the UI image with github.sha",
        ),
    ]
