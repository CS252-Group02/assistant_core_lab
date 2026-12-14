"""Regression tests for the Lab 09 GitHub Actions contract checker."""

from pathlib import Path

import pytest

from scripts.lab9_ci_contract import validate_ci_workflow

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "ci.yml"


def _result_for(text: str, label: str):
    return next(result for result in validate_ci_workflow(text) if result.label == label)


def test_current_workflow_satisfies_ci_contract():
    results = validate_ci_workflow(WORKFLOW_PATH.read_text(encoding="utf-8"))

    failures = [result.label for result in results if not result.passed]
    assert not failures, f"CI contract failures: {failures}"


@pytest.mark.parametrize(
    ("old", "new", "label"),
    [
        (
            "  pull_request:\n",
            "",
            "CI runs on pull requests",
        ),
        (
            'branches: [main]\n',
            'branches: [release]\n',
            "CI runs on pushes to main",
        ),
        (
            'contents: read\n',
            'contents: write\n',
            "CI permissions are read-only",
        ),
        (
            'python-version: "3.12"\n',
            'python-version: "3.11"\n',
            "test job uses Python 3.12",
        ),
        (
            " -r requirements-ui.txt",
            "",
            "test job installs application and UI/test dependencies",
        ),
        (
            "LLM_PROVIDER: stub\n",
            "LLM_PROVIDER: openai\n",
            "test job uses the offline LLM stub",
        ),
        (
            "run: ruff check .",
            "run: ruff check src",
            "CI runs Ruff",
        ),
        (
            "run: pytest -q",
            "run: pytest tests",
            "CI runs pytest",
        ),
        (
            "python redteam/run_redteam.py",
            "python redteam/other.py",
            "CI runs the Lab 08 red-team suite",
        ),
        (
            "python eval/compare_paths.py",
            "python eval/other.py",
            "CI runs the offline evaluation",
        ),
        (
            "needs: test",
            "needs: lint",
            "Docker job waits for tests",
        ),
        (
            "study-assistant-api:${{ github.sha }}",
            "study-assistant-api:latest",
            "CI builds the API image with the commit SHA tag",
        ),
        (
            "study-assistant-ui:${{ github.sha }}",
            "study-assistant-ui:latest",
            "CI builds the UI image with the commit SHA tag",
        ),
    ],
)
def test_missing_ci_requirement_is_reported(old, new, label):
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert old in workflow

    result = _result_for(workflow.replace(old, new, 1), label)

    assert not result.passed
    assert result.hint


def test_live_llm_key_reference_is_rejected():
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    workflow = workflow.replace(
        "      LLM_PROVIDER: stub\n",
        "      LLM_PROVIDER: stub\n      LLM_API_KEY: ${{ secrets.LLM_API_KEY }}\n",
        1,
    )

    result = _result_for(workflow, "CI does not require a live LLM API key")

    assert not result.passed


def test_malformed_workflow_is_reported():
    results = validate_ci_workflow("jobs: [")

    assert len(results) == 1
    assert results[0].label == "CI workflow is valid YAML"
    assert not results[0].passed
