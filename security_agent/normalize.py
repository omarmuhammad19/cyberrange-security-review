"""Converts raw scanner output into one consistent finding shape:
{id, title, file, line, severity, confidence, source, cwe, raw_text}
"""

_SEVERITY_MAP = {"HIGH": "High", "MEDIUM": "Medium", "LOW": "Low", "UNDEFINED": "Low"}


def normalize_bandit(raw_results):
    findings = []
    for r in raw_results:
        findings.append({
            "id": f"BANDIT-{r.get('test_id')}-{r.get('line_number')}",
            "title": r.get("test_name", "unknown"),
            "file": r.get("filename", "").lstrip(".\\/"),
            "line": r.get("line_number"),
            "severity": _SEVERITY_MAP.get(r.get("issue_severity", "LOW"), "Low"),
            "confidence": _SEVERITY_MAP.get(r.get("issue_confidence", "LOW"), "Low"),
            "source": "bandit",
            "cwe": (r.get("issue_cwe") or {}).get("id"),
            "raw_text": r.get("issue_text", ""),
        })
    return findings


def normalize_pip_audit(raw_results):
    """raw_results is the full pip-audit JSON object:
    {"dependencies": [{"name":..., "version":..., "vulns":[...]}], "fixes": []}
    """
    findings = []
    seen_ids = set()
    dependencies = raw_results.get("dependencies", []) if isinstance(raw_results, dict) else []

    for pkg in dependencies:
        name = pkg.get("name", "unknown")
        version = pkg.get("version", "")
        for vuln in pkg.get("vulns", []):
            vuln_id = vuln.get("id", "unknown")
            finding_id = f"PIPAUDIT-{name}-{vuln_id}"
            if finding_id in seen_ids:
                continue  # de-duplicate repeated entries for the same package+CVE
            seen_ids.add(finding_id)
            findings.append({
                "id": finding_id,
                "title": f"Vulnerable dependency: {name} {version} ({vuln_id})",
                "file": "requirements.txt",
                "line": None,
                "severity": "High",  # known CVE in a dependency, treated as High by default
                "confidence": "High",
                "source": "pip-audit",
                "cwe": None,
                "raw_text": " ".join(vuln.get("description", "").split())[:300],
            })
    return findings