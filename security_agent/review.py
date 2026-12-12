"""Entry point for the Security Review Agent.
Usage: python security_agent/review.py
Reads changed files vs origin/main, runs scanners, validates findings,
and writes Markdown + JSON reports under security_reports/.
This script never modifies, commits, or merges code — it only reads
and reports.
"""
import sys

from scanners import run_bandit, run_pip_audit
from diff_utils import get_changed_python_files, get_changed_line_numbers
from normalize import normalize_bandit, normalize_pip_audit
from stride import classify
from validate import load_approved_false_positives, validate
from report import write_reports


def main():
    scan_errors = []

    changed_files, err = get_changed_python_files()
    if err:
        scan_errors.append(err)

    changed_lines_by_file = {}
    for f in changed_files:
        lines, err = get_changed_line_numbers(f)
        if err:
            scan_errors.append(err)
        changed_lines_by_file[f] = lines

    # Scan only the Python files this PR actually changed. If none changed there is
    # nothing for Bandit to look at, and the report says so rather than silently
    # scanning a file the PR never touched.
    bandit_findings = []
    if not changed_files:
        scan_errors.append("no changed Python files in this PR; Bandit was not run")
    for path in changed_files:
        bandit_raw, err = run_bandit(path)
        if err:
            scan_errors.append(err)
            continue
        bandit_findings.extend(normalize_bandit(bandit_raw))

    pip_audit_raw, err = run_pip_audit("requirements.txt")
    if err:
        scan_errors.append(err)
    pip_findings = normalize_pip_audit(pip_audit_raw)

    all_findings = bandit_findings + pip_findings
    approved_fps = load_approved_false_positives()

    processed = []
    for finding in all_findings:
        stride_cat, stride_reason = classify(finding)
        finding["stride_category"] = stride_cat
        finding["stride_reason"] = stride_reason

        status, note = validate(finding, changed_lines_by_file, approved_fps)
        finding["status"] = status
        finding["validation_note"] = note

        processed.append(finding)

    md_path, json_path = write_reports(processed, scan_errors)
    print(f"Wrote reports:\n  {md_path}\n  {json_path}")

    confirmed_count = sum(1 for f in processed if f["status"] == "confirmed")
    print(f"Confirmed findings needing human review: {confirmed_count}")
    # Exit code 0 always: this agent reports, it never blocks the PR
    # or takes automatic action. Humans decide what happens next.
    sys.exit(0)


if __name__ == "__main__":
    main()