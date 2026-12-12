# Security Review Agent

Analyzes a pull request's changes (not the whole codebase) by running
Bandit and pip-audit, merging their output into one format, checking
each finding's context, mapping it to STRIDE, and producing a report.

## How to run it locally

From the repository root:
```
pip install bandit pip-audit
python security_agent/review.py
```
Both scanners must be on PATH. If one is missing the run still completes and the report says which scanner did not run.

Reports are written to `security_reports/` as a timestamped
`.md` (for people) and `.json` (for tooling) pair.

## How it decides what to review

- **Bandit findings** are limited to lines actually changed in this
  branch compared to `origin/main` (via `git diff`). A Bandit warning
  on an untouched line is marked `out_of_scope`.
- **pip-audit findings** (vulnerable dependencies) are always included
  even if `requirements.txt` itself was not touched in this PR,
  because a known CVE in an existing dependency is a real risk
  regardless of what this particular PR changed.

## False positives

`security_agent/false_positives.json` stores finding IDs a human has
already reviewed and dismissed, with who approved it and why. Once a
finding ID is listed there, future runs mark it `likely_false_positive`
automatically instead of raising it again. Only add entries to this
file after a human has actually reviewed the finding — the agent
never adds to it on its own.

## Limitations

- Only Bandit (Python code) and pip-audit (dependencies) are run; it
  does not scan JavaScript, HTML templates, or infrastructure code.
- Context validation uses simple, explainable rules (e.g. "is this in
  a test file?"), not deep semantic analysis, so it can still produce
  false positives or miss issues a human would catch.
- It never modifies code, comments on the PR, or merges anything. A
  human must read the report and decide what to do.

## CI integration

`.github/workflows/security-review.yml` runs this on every pull
request targeting `main` and uploads the generated report as a build
artifact (Actions tab → the workflow run → Artifacts).