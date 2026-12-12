import pathlib
import re

APP = pathlib.Path(__file__).resolve().parents[1] / "app.py"


def test_secret_key_is_not_hardcoded():
    src = APP.read_text(encoding="utf-8")
    assert "cyberrange-dev-secret-change-me" not in src
    assert re.search(r"(environ|getenv)(\.get)?\s*[\(\[]\s*[\"']SECRET_KEY", src), \
        "SECRET_KEY must be read from the environment"


def test_debug_is_not_hardcoded_on():
    src = APP.read_text(encoding="utf-8")
    assert "debug=True" not in src, "debug must not be hardcoded on"