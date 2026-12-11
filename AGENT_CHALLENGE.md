# CyberRange — Security Review Agent&nbsp;

## Objective

Build an AI-assisted security review agent that analyzes GitHub Pull Requests (PRs) for the CyberRange Flask application. It should help reviewers identify, validate, and prioritize security issues—not replace human review.

## Requirements

- Review only files and lines changed in the PR.  
- Run at least two security scanners, such as Bandit, Semgrep, and `pip-audit`.  
- Normalize scanner results into a common finding format and correlate duplicate or related findings.  
- Validate findings using code context; distinguish actionable issues from likely false positives.  
- Map validated findings to STRIDE categories and explain the reasoning.  
- Assign severity and confidence, with supporting evidence.  
- Keep a record of reviewed false positives so they can be recognized in future reviews. False-positive decisions must be human-approved and scoped appropriately.  
- Handle scanner errors or unavailable tools gracefully and report what was not scanned.  
- Generate both Markdown and JSON reports.  
- Integrate with GitHub Actions to run on PR events and upload the report as an artifact. A PR comment or summary may also be provided.  
- Require human review and approval. The agent must not automatically modify, commit, or merge source code.

## Report Contents

Each finding should include:

- Finding ID and title  
- File and line number(s)  
- Severity and confidence  
- Security category / STRIDE mapping  
- Evidence and explanation  
- Potential impact  
- Recommended remediation  
- Human-review status

## Deliverables

- Agent implementation under `security_agent/`  
- GitHub Actions workflow under `.github/workflows/security-review.yml`  
- Generated reports under `security_reports/`  
- Completed `AGENT_CHALLENGE.md`  
- README documentation describing setup, execution, limitations, and how reviewers use the results

## Evaluation Focus

The solution should demonstrate meaningful scanner integration, PR-change awareness, finding correlation, contextual validation, explainable STRIDE mapping, false-positive handling, useful reports, graceful failure handling, and a clear human-in-the-loop workflow.

## Completion Notes

Implemented under `security_agent/`:
- `scanners.py` — runs Bandit and pip-audit, handles missing tools or timeouts gracefully.
- `diff_utils.py` — computes files and line numbers changed vs `origin/main`.
- `normalize.py` — converts both scanners' output into one common finding shape, de-duplicating repeated dependency findings.
- `stride.py` — maps each finding to a STRIDE category with a written reason.
- `validate.py` — marks findings outside the PR's changed lines as out of scope, applies a context rule for test files, and checks `false_positives.json` for previously human-approved dismissals.
- `report.py` — writes a Markdown and a JSON report to `security_reports/`.
- `review.py` — orchestrates the above; never modifies, commits, or merges code.

CI: `.github/workflows/security-review.yml` runs the agent on every PR to `main` and uploads the report as a build artifact.

See `security_agent/README.md` for setup, usage, and limitations.