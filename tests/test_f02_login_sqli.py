from app import app, setup


def test_login_rejects_sql_injection_union_payload():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()

    with app.app_context():
        setup()

    # The classic UNION-based payload that used to bypass authentication
    # entirely and log the attacker in as an arbitrary role.
    payload_identity = (
        "nobody' UNION SELECT 1,'x','x',"
        "'pbkdf2:sha256:1$x$c1c954fd75a235060514385a27983e5476d5bde1cff538a96c20777d0142f339',"
        "'admin' --"
    )

    response = client.post(
        "/login",
        data={"identity": payload_identity, "password": "x"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Invalid credentials." in response.data
    # The attacker must not have reached the dashboard.
    assert b"Sign in to CyberRange" in response.data


def test_login_still_works_for_a_real_account():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()

    with app.app_context():
        setup()

    response = client.post(
        "/login",
        data={"identity": "maya", "password": "MayaPass!2026"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Invalid credentials." not in response.data