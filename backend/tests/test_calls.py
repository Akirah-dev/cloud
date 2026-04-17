from unittest.mock import patch


def _make_agent(client, admin_token, auth_headers, **overrides):
    body = {
        "name": "Carol",
        "pin": "1212",
        "extension": "55708",
        "mobile": "9999999999",
        "did": "8888888888",
        **overrides,
    }
    r = client.post("/agents", headers=auth_headers(admin_token), json=body)
    assert r.status_code == 201, r.text
    r = client.post("/auth/login", json={"name": body["name"], "pin": body["pin"]})
    return r.json()["access_token"]


def test_place_call_happy_path(client, admin_token, auth_headers):
    token = _make_agent(client, admin_token, auth_headers)

    async def fake_ctc(**kwargs):
        return ("https://qkonnect.io/api/ctc-makecall-global.php?api_key=x", "OK")

    with patch("app.routes.calls.place_click_to_call", side_effect=fake_ctc):
        r = client.post(
            "/calls",
            headers=auth_headers(token),
            json={"customer_number": "8860870958"},
        )
    assert r.status_code == 202, r.text
    body = r.json()
    assert body["ok"] is True
    # Ensure API key is redacted in whatever we return
    assert "api_key=x" not in body["request_url"]
    assert "<redacted>" in body["request_url"]


def test_place_call_requires_extension(client, admin_token, auth_headers):
    token = _make_agent(
        client,
        admin_token,
        auth_headers,
        name="Dave",
        pin="3434",
        extension=None,
        mobile=None,
    )
    r = client.post(
        "/calls",
        headers=auth_headers(token),
        json={"customer_number": "8860870958"},
    )
    assert r.status_code == 400


def test_list_calls_scoped_to_agent(client, admin_token, auth_headers):
    token = _make_agent(client, admin_token, auth_headers, name="Eve", pin="5656")

    async def fake_ctc(**kwargs):
        return ("https://qkonnect.io/api/ctc-makecall-global.php?api_key=x", "OK")

    with patch("app.routes.calls.place_click_to_call", side_effect=fake_ctc):
        r1 = client.post(
            "/calls", headers=auth_headers(token), json={"customer_number": "8000000111"}
        )
        r2 = client.post(
            "/calls", headers=auth_headers(token), json={"customer_number": "8000000222"}
        )
        assert r1.status_code == 202, r1.text
        assert r2.status_code == 202, r2.text

    r = client.get("/calls", headers=auth_headers(token))
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 2
    dests = {c["destination_number"] for c in data}
    assert dests == {"8000000111", "8000000222"}
