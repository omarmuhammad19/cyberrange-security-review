"""Figures out which files and which line numbers changed compared to
the base branch, so the agent only reports on new/changed code.
"""
import re
import subprocess


def get_changed_python_files(base_ref="origin/main"):
    """Returns a list of .py files changed vs base_ref."""
    try:
        proc = subprocess.run(
            ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
            capture_output=True, text=True, timeout=30, check=True,
        )
        files = [f for f in proc.stdout.splitlines() if f.endswith(".py")]
        return files, None
    except Exception as e:
        return [], f"could not compute changed files: {e}"


def get_changed_line_numbers(file_path, base_ref="origin/main"):
    """Returns the set of line numbers added/modified in file_path,
    parsed from a unified diff's @@ hunk headers and + lines.
    """
    try:
        proc = subprocess.run(
            ["git", "diff", "-U0", f"{base_ref}...HEAD", "--", file_path],
            capture_output=True, text=True, timeout=30, check=True,
        )
    except Exception as e:
        return set(), f"could not diff {file_path}: {e}"

    changed = set()
    current_line = None
    for line in proc.stdout.splitlines():
        hunk = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))?", line)
        if hunk:
            current_line = int(hunk.group(1))
            continue
        if current_line is None:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            changed.add(current_line)
            current_line += 1
        elif line.startswith("-") and not line.startswith("---"):
            continue  # removed lines don't advance the new-file counter
        else:
            current_line += 1
    return changed, None
