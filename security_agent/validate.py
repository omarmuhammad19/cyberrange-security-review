"""Applies simple, explainable context rules to decide whether a
finding is likely a real issue or a likely false positive, and loads
a human-approved false-positive list so previously-dismissed findings
are recognized automatically next time.
"""
import json
import os

FP_FILE = os.path.join(os.path.dirname(__file__), "false_positives.json")


def load_approved_false_positives():
    if not os.path.exists(FP_FILE):
        return {}
    with open(FP_FILE) as f:
        return json.load(f)


def is_in_test_file(finding):
    f = (finding.get("file") or "").replace("\\", "/")
    return f.startswith("tests/") or "/tests/" in f or f.startswith("test_")


def is_within_changed_lines(finding, changed_lines_by_file):
    if finding.get("line") is None:
        return True  # dependency findings have no line number; always in scope
    lines = changed_lines_by_file.get(finding.get("file"), set())
    return finding.get("line") in lines


def validate(finding, changed_lines_by_file, approved_fps):
    """Returns (status, confidence_adjustment_note) where status is one
    of: 'confirmed', 'likely_false_positive', 'out_of_scope'."""

    # 1. Out of scope: not in the lines this PR actually changed.
    if not is_within_changed_lines(finding, changed_lines_by_file):
        return "out_of_scope", "Finding is outside the lines changed by this PR."

    # 2. Already reviewed and dismissed by a human before.
    if finding["id"] in approved_fps:
        entry = approved_fps[finding["id"]]
        return "likely_false_positive", f"Previously marked false positive by {entry.get('approved_by','a reviewer')}: {entry.get('reason','')}"

    # 3. Context rule: findings inside test files are usually not exploitable in production.
    if is_in_test_file(finding):
        return "likely_false_positive", "Finding is located in a test file, not production code; lowered confidence."

    return "confirmed", "No context rule reduced confidence; treat as a real finding pending human review."