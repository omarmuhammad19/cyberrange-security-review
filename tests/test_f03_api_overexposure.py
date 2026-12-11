from app import app, setup


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_api_challenge_hides_flag_hash_and_blocks_unpublished():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()
    with app.app_context():
        setup()

    _login(client, "maya", "MayaPass!2026")

    # Published challenge: flag_hash must not be exposed.
    resp = client.get("/api/challenge/1")
    assert resp.status_code == 200
    assert "flag_hash" not in resp.get_json()

    # Unpublished challenge: must behave as if it does not exist.
    resp = client.get("/api/challenge/3")
    assert resp.status_code == 404


def test_api_team_activity_blocks_non_members_and_hides_flag_text():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()
    with app.app_context():
        setup()

    _login(client, "maya", "MayaPass!2026")  # maya is on team 1, not team 2

    # Not a member of team 2: forbidden.
    resp = client.get("/api/team/2/activity")
    assert resp.status_code == 403

    # Her own team (team 1) still works, but without the raw flag text.
    resp = client.get("/api/team/1/activity")
    assert resp.status_code == 200
    for row in resp.get_json():
        assert "submitted_flag" not in row