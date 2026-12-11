import os

from app import app


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_path_traversal_outside_uploads_is_blocked():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/challenge-file/..%2f..%2fapp.py")

    assert resp.status_code == 404


def test_legitimate_upload_file_still_downloads():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    upload_dir = app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    sample_path = os.path.join(upload_dir, "f06_sample.txt")
    with open(sample_path, "w") as f:
        f.write("sample challenge file content")

    try:
        resp = client.get("/challenge-file/f06_sample.txt")
        assert resp.status_code == 200
        assert b"sample challenge file content" in resp.data
    finally:
        try:
            os.remove(sample_path)
        except PermissionError:
            pass