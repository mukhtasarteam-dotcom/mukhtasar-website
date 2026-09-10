"""Criterion: Secure admin management.

Unauthenticated admin APIs are blocked; valid seeded credentials create an
httpOnly session cookie; logout invalidates access.
"""

ADMIN_EMAIL = "admin@mokhtasar.com"
ADMIN_PASSWORD = "Cf7i7YNG24XyXgg2"


def test_unauthenticated_admin_endpoints_are_blocked(client):
    for path in ["/admin/comments", "/admin/reports", "/admin/ratings", "/admin/news", "/admin/content"]:
        response = client.get(path)
        assert response.status_code in (401, 403), f"{path} -> {response.status_code}: {response.text[:200]}"


def test_invalid_credentials_are_rejected(client):
    response = client.post("/auth/admin/login", json={"email": ADMIN_EMAIL, "password": "wrong-password"})
    assert response.status_code in (401, 403), response.text[:300]


def test_valid_login_creates_httponly_session_and_logout_invalidates_it(client):
    login = client.post("/auth/admin/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert login.status_code == 200, login.text[:300]
    set_cookie = login.headers.get("set-cookie", "")
    assert "mkhtasar_admin_session" in set_cookie
    assert "httponly" in set_cookie.lower()

    session = client.get("/auth/admin/session")
    assert session.status_code == 200
    assert session.json()["authenticated"] is True

    authed = client.get("/admin/comments")
    assert authed.status_code == 200, authed.text[:300]

    logout = client.post("/auth/admin/logout")
    assert logout.status_code == 200

    after_logout = client.get("/admin/comments")
    assert after_logout.status_code in (401, 403), after_logout.text[:300]
