def test_login_success(client):
    r = client.post("/auth/login", json={"name": "Admin", "pin": "1234"})
    assert r.status_code == 200
    data = r.json()
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0
    assert data["agent"]["is_admin"] is True


def test_login_bad_pin(client):
    r = client.post("/auth/login", json={"name": "Admin", "pin": "9999"})
    assert r.status_code == 401


def test_me(client, admin_token, auth_headers):
    r = client.get("/auth/me", headers=auth_headers(admin_token))
    assert r.status_code == 200
    assert r.json()["name"] == "Admin"


def test_me_requires_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
