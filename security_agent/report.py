"""Generates the two required report formats from a list of
fully-processed findings."""
import json
import os
from datetime import datetime, timezone

OUT_DIR = "security_reports"


def _severity_rank(sev):
    return {"High": 0, "Medium": 1, "Low": 2}.get(sev, 3)


# Impact and remediation are derived from the finding's STRIDE category, so the
# text says something specific about that class of issue instead of repeating one
# fixed sentence for every finding. Unknown categories get an honest fallback.
_IMPACT_BY_STRIDE = {
    "Spoofing": "An attacker can act as another principal, so actions taken in that identity cannot be trusted.",
    "Tampering": "Data or configuration can be changed without authorization, so stored records and results stop being trustworthy.",
    "Repudiation": "Actions cannot be reliably attributed to the principal that performed them.",
    "Information Disclosure": "Data the caller is not entitled to can be read, including secrets that allow further compromise.",
    "Denial of Service": "One caller can exhaust the resource and make the feature unavailable to everyone else.",
    "Elevation of Privilege": "A caller can gain capabilities beyond their role, up to running code or controlling the deployment.",
}
_REMEDIATION_BY_STRIDE = {
    "Spoofing": "Remove the fixed or default credential and require an authenticated identity on every request.",
    "Tampering": "Validate and parameterize every input that reaches a query, a file path, or a state change.",
    "Repudiation": "Attribute every change to the server-side identity and log it; never trust a client-supplied actor.",
    "Information Disclosure": "Check authorization before reading the resource and return only the fields the caller may see.",
    "Denial of Service": "Add rate limiting and bound the work a single request can trigger.",
    "Elevation of Privilege": "Enforce the role check on the server and never accept privileges from client input.",
}


def _impact(finding):
    text = _IMPACT_BY_STRIDE.get(
        finding.get("stride_category"),
        "The finding is on a path reachable by untrusted input, so the impact depends on what that path exposes.",
    )
    return f"{text} Severity is {finding.get('severity', 'unknown')}."


def _remediation(finding):
    if finding.get("source") == "pip-audit":
        return ("Upgrade the pinned version in requirements.txt to a release that is not affected "
                "by this advisory, then re-run pip-audit to confirm the finding is gone.")
    return _REMEDIATION_BY_STRIDE.get(
        finding.get("stride_category"),
        "Review the finding in context and apply the control the scanner recommends for this check before merging.",
    )


def write_reports(findings, scan_errors):
    os.makedirs(OUT_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    for f in findings:
        f["potential_impact"] = _impact(f)
        f["recommended_remediation"] = _remediation(f)

    json_path = os.path.join(OUT_DIR, f"report_{timestamp}.json")
    md_path = os.path.join(OUT_DIR, f"report_{timestamp}.md")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "scan_errors": scan_errors,
            "findings": findings,
        }, f, indent=2)

    confirmed = [f for f in findings if f["status"] == "confirmed"]
    fps = [f for f in findings if f["status"] == "likely_false_positive"]
    out_of_scope = [f for f in findings if f["status"] == "out_of_scope"]
    confirmed.sort(key=lambda f: _severity_rank(f["severity"]))

    lines = []
    lines.append("# Security Review Agent Report\n")
    lines.append(f"Generated: {datetime.now(timezone.utc).isoformat()}\n")

    if scan_errors:
        lines.append("## Scanner issues\n")
        for e in scan_errors:
            lines.append(f"- ⚠️ {e}\n")
        lines.append("")

    lines.append(f"## Summary\n")
    lines.append(f"- Confirmed findings requiring review: **{len(confirmed)}**\n")
    lines.append(f"- Likely false positives: **{len(fps)}**\n")
    lines.append(f"- Out of scope (outside this PR's changed lines): **{len(out_of_scope)}**\n")

    lines.append("\n## Confirmed findings\n")
    if not confirmed:
        lines.append("_None._\n")
    for f in confirmed:
        lines.append(f"### {f['id']} — {f['title']}\n")
        lines.append(f"- **File / line:** `{f['file']}`"
                    + (f":{f['line']}" if f['line'] else "") + "\n")
        lines.append(f"- **Severity:** {f['severity']}  |  **Confidence:** {f['confidence']}\n")
        lines.append(f"- **STRIDE category:** {f['stride_category']}\n")
        lines.append(f"  - *Why:* {f['stride_reason']}\n")
        lines.append(f"- **Evidence:** {f['raw_text']}\n")
        lines.append(f"- **Potential impact:** {f['potential_impact']}\n")
        lines.append(f"- **Recommended remediation:** {f['recommended_remediation']}\n")
        lines.append(f"- **Source scanner:** {f['source']}\n")
        lines.append(f"- **Human review status:** Pending\n")
        lines.append("")

    lines.append("\n## Likely false positives (not blocking, please confirm)\n")
    if not fps:
        lines.append("_None._\n")
    for f in fps:
        lines.append(f"- `{f['id']}` — {f['title']} ({f['file']}"
                    + (f":{f['line']}" if f['line'] else "") + ") — " + f['validation_note'] + "\n")

    with open(md_path, "w", encoding="utf-8") as f:
        f.writelines(lines)

    return md_path, json_path