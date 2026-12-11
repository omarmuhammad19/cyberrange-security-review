from app import app


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_player_cannot_see_unpublished_challenge_in_list():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/competition/1")

    assert resp.status_code == 200
    assert b"Team Spirit" not in resp.data


def test_player_cannot_open_unpublished_challenge_directly():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/challenge/3")

    assert resp.status_code == 404


def test_player_can_still_see_published_challenge():
    client = app.test_client()
    _login(client, "maya", "MayaPass!2026")

    resp = client.get("/challenge/1")

    assert resp.status_code == 200
    assert b"Cookie Crumbs" in resp.data


def test_admin_can_still_preview_unpublished_challenge():
    client = app.test_client()
    _login(client, "admin", "AdminPass!2026")

    resp = client.get("/challenge/3")

    assert resp.status_code == 200