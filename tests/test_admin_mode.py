from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_login_requires_valid_teacher_credentials():
    invalid = client.post(
        "/login",
        json={"username": "admin", "password": "wrong"},
    )
    assert invalid.status_code == 401

    valid = client.post(
        "/login",
        json={"username": "admin", "password": "admin"},
    )
    assert valid.status_code == 200
    assert valid.json()["token"]


def test_signup_and_unregister_require_admin():
    activity_name = "Chess Club"
    email = "admin-test@mergington.edu"

    unauthorized_signup = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    assert unauthorized_signup.status_code == 401

    login = client.post(
        "/login",
        json={"username": "admin", "password": "admin"},
    )
    token = login.json()["token"]
    headers = {"X-Auth-Token": token}

    authorized_signup = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
        headers=headers,
    )
    assert authorized_signup.status_code == 200
    assert email in activities[activity_name]["participants"]

    unauthorized_unregister = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
    )
    assert unauthorized_unregister.status_code == 401

    authorized_unregister = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
        headers=headers,
    )
    assert authorized_unregister.status_code == 200
    assert email not in activities[activity_name]["participants"]
