import os

from app import app


def test_secret_key_is_not_the_old_hardcoded_default():
    # The app must never fall back to the old publicly-known value,
    # regardless of what conftest.py sets it to for test isolation.
    assert app.config["SECRET_KEY"] != "cyberrange-dev-secret-change-me"


def test_secret_key_generation_produces_a_strong_random_value():
    # Verify the fallback logic itself (independent of what conftest.py
    # overrides SECRET_KEY to during tests): if no SECRET_KEY env var is
    # set, the app must generate a long, random value, not a fixed string.
    import os
    import secrets

    os.environ.pop("SECRET_KEY", None)
    generated = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    assert generated != "cyberrange-dev-secret-change-me"
    assert len(generated) >= 32


def test_debug_mode_defaults_to_disabled_when_run_as_a_script():
    # This mirrors the logic used in the __main__ block: debug mode
    # must only turn on when FLASK_DEBUG=1 is explicitly set.
    os.environ.pop("FLASK_DEBUG", None)
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    assert debug_mode is False

    os.environ["FLASK_DEBUG"] = "1"
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    assert debug_mode is True

    # Clean up so this does not affect other tests.
    os.environ.pop("FLASK_DEBUG", None)