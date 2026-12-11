from app import app


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_search_does_not_execute_template_expressions():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/search?q={{7*7}}")

    assert resp.status_code == 200
    # The literal expression must be shown back, never evaluated.
    assert b"{{7*7}}" in resp.data
    assert b">49<" not in resp.data
    assert b"49</" not in resp.data


def test_search_does_not_leak_server_config():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/search?q={{config}}")

    assert resp.status_code == 200
    assert b"{{config}}" in resp.data
    assert b"SECRET_KEY" not in resp.data


def test_search_still_finds_matching_challenges():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/search?q=cookie")

    assert resp.status_code == 200
    assert b"Cookie Crumbs" in resp.data