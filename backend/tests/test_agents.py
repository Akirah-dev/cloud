def test_admin_creates_agent_and_agent_logs_in(client, admin_token, auth_headers):
    r = client.post(
        "/agents",
        headers=auth_headers(admin_token),
        json={
            "name": "Alice",
            "pin": "4242",
            "extension": "55708",
            "mobile": "9999999999",
            "did": "8888888888",
        },
    )
    assert r.status_code == 201, r.text
    alice = r.json()
    assert alice["extension"] == "55708"
    assert alice["did"] == "8888888888"

    # List
    r = client.get("/agents", headers=auth_headers(admin_token))
    assert r.status_code == 200
    names = [a["name"] for a in r.json()]
    assert "Alice" in names

    # Alice can log in
    r = client.post("/auth/login", json={"name": "Alice", "pin": "4242"})
    assert r.status_code == 200
    alice_token = r.json()["access_token"]

    # Alice cannot list agents (not admin)
    r = client.get("/agents", headers=auth_headers(alice_token))
    assert r.status_code == 403


def test_duplicate_agent_name_conflict(client, admin_token, auth_headers):
    client.post(
        "/agents",
        headers=auth_headers(admin_token),
        json={"name": "Bob", "pin": "1111"},
    )
    r = client.post(
        "/agents",
        headers=auth_headers(admin_token),
        json={"name": "Bob", "pin": "2222"},
    )
    assert r.status_code == 409
