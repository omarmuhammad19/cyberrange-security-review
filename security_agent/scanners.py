"""Runs each security scanner and returns its raw output.
Each function returns (results, error). If a scanner fails or is
missing, error is a string describing what happened and results is [].
This lets the rest of the agent report "what was not scanned" instead
of crashing the whole review.
"""
import json
import subprocess


def run_bandit(target_path="app.py"):
    try:
        proc = subprocess.run(
            ["bandit", "-r", target_path, "-f", "json"],
            capture_output=True, text=True, timeout=120,
        )
        # Bandit exits non-zero when it finds issues; that's normal,
        # not a failure. A real failure is when it can't produce JSON.
        data = json.loads(proc.stdout)
        return data.get("results", []), None
    except FileNotFoundError:
        return [], "bandit is not installed or not on PATH"
    except subprocess.TimeoutExpired:
        return [], "bandit timed out after 120 seconds"
    except json.JSONDecodeError:
        return [], f"bandit produced invalid JSON output: {proc.stderr[:300]}"
    except Exception as e:
        return [], f"bandit failed unexpectedly: {e}"


def run_pip_audit(requirements_path="requirements.txt"):
    try:
        proc = subprocess.run(
            ["pip-audit", "-r", requirements_path, "-f", "json"],
            capture_output=True, text=True, timeout=120,
        )
        data = json.loads(proc.stdout)
        # pip-audit's JSON is a list of {"name","version","vulns":[...]}
        return data, None
    except FileNotFoundError:
        return [], "pip-audit is not installed or not on PATH"
    except subprocess.TimeoutExpired:
        return [], "pip-audit timed out after 120 seconds"
    except json.JSONDecodeError:
        return [], f"pip-audit produced invalid JSON output: {proc.stderr[:300]}"
    except Exception as e:
        return [], f"pip-audit failed unexpectedly: {e}"