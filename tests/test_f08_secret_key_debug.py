import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEV_DEFAULT = "cyberrange-dev-secret-change-me"


def _secret_key_from_a_fresh_import(env_value):
    """Import app.py in a clean interpreter with a controlled environment and
    return the SECRET_KEY the application actually ends up with. Testing the
    behaviour instead of grepping the source means this catches any fallback
    to a published default, however it is written."""
    env = dict(os.environ)
    env.pop("SECRET_KEY", None)
    if env_value is not None:
        env["SECRET_KEY"] = env_value
    proc = subprocess.run(
        [sys.executable, "-c", "import app; print(app.app.config['SECRET_KEY'])"],
        cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout.strip()


def test_secret_key_is_never_the_published_default():
    generated = _secret_key_from_a_fresh_import(None)
    assert generated, "the app must always end up with a SECRET_KEY"
    assert generated != DEV_DEFAULT, "without SECRET_KEY set, the app must not fall back to the published dev default"
    assert len(generated) >= 32, "the generated key must be long enough to sign session cookies"

    supplied = _secret_key_from_a_fresh_import("operator-supplied-key")
    assert supplied == "operator-supplied-key", "an operator-supplied SECRET_KEY must be used as given"


def test_debug_is_not_hardcoded_on():
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "debug=True" not in src, "debug must not be hardcoded on"