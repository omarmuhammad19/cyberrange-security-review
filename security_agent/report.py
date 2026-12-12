"""Generates the two required report formats from a list of
fully-processed findings."""
import json
import os
from datetime import datetime, timezone

OUT_DIR = "security_reports"


def _severity_rank(sev):
    return {"High": 0, "Medium": 1, "Low": 2}.get(sev, 3)


def write_reports(findings, scan_errors):
    os.makedirs(OUT_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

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
        lines.append(f"- **Source scanner:** {f['source']}\n")
        lines.append(f"- **Human review status:** Pending\n")
        lines.append("")

    lines.append("\n## Likely false positives (not blocking, please confirm)\n")
    if not fps:
        lines.append("_None._\n")
    for f in fps:
        lines.append(f"- `{f['id']}` — {f['title']} ({f['file']}"
                    + (f":{f['line']}" if f['line'] else "") + ") — {f['validation_note']}\n")

    with open(md_path, "w", encoding="utf-8") as f:
        f.writelines(line + "\n" for line in lines)

    return md_path, json_path