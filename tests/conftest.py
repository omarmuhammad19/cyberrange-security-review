import os
import tempfile

import pytest

from app import app as flask_app
from app import setup


@pytest.fixture(autouse=True)
def isolated_database():
    """Give every test a brand-new, empty SQLite file so tests never
    see data left over from manual testing or from other tests."""
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)

    original_db_path = flask_app.config.get("DATABASE")
    flask_app.config["DATABASE"] = path
    flask_app.config.update(TESTING=True, SECRET_KEY="test-only-secret")

    with flask_app.app_context():
        setup()

    yield

    flask_app.config["DATABASE"] = original_db_path
    os.remove(path)