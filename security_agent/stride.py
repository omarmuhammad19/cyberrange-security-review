"""Maps a finding to a STRIDE category with a short explanation.
Unknown test IDs default to Tampering with a generic note, so every
finding always gets a STRIDE label (never left blank).
"""

_STRIDE_TABLE = {
    "flask_debug_true": ("Elevation of Privilege",
        "Debug mode exposes an interactive code-execution console to anyone who can trigger a server error."),
    "hardcoded_password_string": ("Spoofing",
        "A fixed credential/secret lets an attacker impersonate a legitimate principal without needing the real secret."),
    "hardcoded_password_default": ("Spoofing",
        "A fixed credential/secret lets an attacker impersonate a legitimate principal without needing the real secret."),
    "hardcoded_sql_expressions": ("Tampering",
        "Unsanitized input reaching a SQL statement lets an attacker alter the query's logic or data."),
    "request_with_no_cert_validation": ("Spoofing",
        "Disabling certificate validation lets an attacker impersonate the remote server (MITM)."),
    "subprocess_popen_with_shell_equals_true": ("Tampering",
        "Shell=True with untrusted input can let an attacker inject arbitrary shell commands."),
    "yaml_load": ("Tampering",
        "Unsafe deserialization can let an attacker construct arbitrary objects or execute code."),
    "weak_cryptographic_key": ("Information Disclosure",
        "A weak key/algorithm makes it feasible to break confidentiality or forge integrity."),
}


def classify(finding):
    source = finding.get("source")
    if source == "pip-audit":
        return "Tampering", "A known vulnerability in a dependency can be exploited to tamper with or compromise the application."
    key = finding.get("title", "")
    if key in _STRIDE_TABLE:
        return _STRIDE_TABLE[key]
    return "Tampering", "No specific mapping found for this check; defaulted to Tampering as the most common category for code-level findings. A human reviewer should confirm."