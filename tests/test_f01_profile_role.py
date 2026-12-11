from app import app, db, setup


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_user_cannot_promote_self_to_admin_via_profile():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()

    with app.app_context():
        setup()

    # Log in as maya, a regular player.
    login_resp = _login(client, "maya", "MayaPass!2026")
    assert login_resp.status_code == 200

    # Attacker tries to send role=admin on the profile form.
    client.post(
        "/profile",
        data={"email": "maya@cyberrange.local", "role": "admin"},
    )

    # The role in the database must still be "player".
    with app.app_context():
        user = db().execute(
            "SELECT role FROM users WHERE username = 'maya'"
        ).fetchone()
    assert user["role"] == "player"

    # /manage must still be forbidden for maya.
    manage_resp = client.get("/manage")
    assert manage_resp.status_code == 403