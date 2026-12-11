from app import app, db, setup


def _login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )


def test_resubmitting_the_same_correct_flag_does_not_award_points_twice():
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    client = app.test_client()
    with app.app_context():
        setup()

    _login(client, "maya", "MayaPass!2026")  # maya is on team 1

    # First correct submission: should award points.
    resp1 = client.post(
        "/submit/1", data={"flag": "flag{cookie_crumbs}"}, follow_redirects=True
    )
    assert b"Correct flag! Points added." in resp1.data

    with app.app_context():
        score_after_first = db().execute(
            "SELECT SUM(points_awarded) AS total FROM solves WHERE team_id=1"
        ).fetchone()["total"]
    assert score_after_first == 100

    # Second submission of the exact same correct flag: must not add points again.
    resp2 = client.post(
        "/submit/1", data={"flag": "flag{cookie_crumbs}"}, follow_redirects=True
    )
    assert b"already solved this challenge" in resp2.data

    with app.app_context():
        score_after_second = db().execute(
            "SELECT SUM(points_awarded) AS total FROM solves WHERE team_id=1"
        ).fetchone()["total"]
    assert score_after_second == 100