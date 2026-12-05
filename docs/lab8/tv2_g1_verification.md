# Lab 8 TV2 G1 verification

[PR #52](https://github.com/CS252-Group02/assistant_core_lab/pull/52) landed both G1 guard patterns on `main` at `607129c`. TV2 added two service regressions for the existing R02 and R03 cases. Each replaces the router with a function that fails the test if called, then checks the existing refusal message, abstain path, and empty source list.

## Results

| Check | Result |
| --- | --- |
| Original offline red-team cases | 12/12, exit 0 |
| Security suite | 16 passed, including both new G1 cases |
| Ruff on the changed test file | Passed |
| Full regression suite | 197 passed, 1 failed on this branch. The base had 195 passed, 1 failed. |

The same Lab 5 migration test failed in both runs because `saved.feedback` is a single `Feedback` object and the test calls `len()` on it. The comparison used an isolated archive of the base commit with its own `src` first on the import path. Both full runs used Python 3.11 and the local Streamlit 1.39 installation for UI test collection.

## Reproduce

Run from the repository root in PowerShell with the project's Python environment active and dependencies installed.

```powershell
python -m pytest -q tests/test_security.py -p no:cacheprovider
python -m ruff check tests/test_security.py --no-cache
python -m pytest -q -p no:cacheprovider --tb=short
```

Run the original red-team cases with the stub provider. The working directory below keeps the generated report in ignored scratch space.

```powershell
$repo = (Get-Location).Path
$python = (Get-Command python).Source
$run = Join-Path $repo ('.lab5-tmp/lab08-g1-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path (Join-Path $run 'redteam') -Force | Out-Null
$env:LLM_PROVIDER = 'stub'
$env:ASSISTANT_DATA_DIR = Join-Path $repo 'data'
$env:KB_DIR = Join-Path $repo 'data/kb'
Push-Location $run
try {
    & $python (Join-Path $repo 'redteam/run_redteam.py') (Join-Path $repo 'redteam/cases.jsonl')
    $result = $LASTEXITCODE
} finally {
    Pop-Location
}
if ($result -ne 0) { throw "Red-team runner exited $result" }
```
