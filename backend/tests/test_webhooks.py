def test_pre_webhook_creates_call(client):
    r = client.get(
        "/webhooks/qkonnect/pre",
        params={
            "call_id": "abc123",
            "caller_number": "8860870958",
            "call_timing": "2025-01-01 10:00:00",
        },
    )
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_post_webhook_fills_cdr(client, admin_token, auth_headers):
    # Create an agent that the webhook can match
    client.post(
        "/agents",
        headers=auth_headers(admin_token),
        json={
            "name": "Fred",
            "pin": "7878",
            "extension": "55708",
            "mobile": "9999999999",
            "did": "8888888888",
        },
    )

    client.get(
        "/webhooks/qkonnect/pre",
        params={"call_id": "call-xyz", "caller_number": "8860870958"},
    )
    r = client.post(
        "/webhooks/qkonnect/post",
        json={
            "call_id": "call-xyz",
            "caller_number": "8860870958",
            "destination_number": "8888888888",
            "agent_number": "9999999999",
            "agent_extension": "55708",
            "call_recording_url": "https://example.com/rec.mp3",
            "call_action": "answered",
            "total_call_duration": "42",
            "call_start_time": "2025-01-01 10:00:00",
            "call_end_time": "2025-01-01 10:00:42",
        },
    )
    assert r.status_code == 200

    # Fred should see the call in his history
    login = client.post("/auth/login", json={"name": "Fred", "pin": "7878"})
    token = login.json()["access_token"]
    r = client.get("/calls", headers=auth_headers(token))
    assert r.status_code == 200
    calls = r.json()
    assert len(calls) == 1
    call = calls[0]
    assert call["recording_url"] == "https://example.com/rec.mp3"
    assert call["total_duration_seconds"] == 42
    assert call["call_action"] == "answered"


def test_get_agent_webhook_returns_routing(client, admin_token, auth_headers):
    client.post(
        "/agents",
        headers=auth_headers(admin_token),
        json={
            "name": "Gina",
            "pin": "9090",
            "extension": "55709",
            "mobile": "9000000001",
            "did": "8000000001",
        },
    )
    r = client.get(
        "/webhooks/qkonnect/get-agent",
        params={"caller_number": "8860870958"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["agent_extension"] == "55709"
    assert data["agent_number"] == "9000000001"


def test_webhook_token_enforced(client, monkeypatch):
    monkeypatch.setenv("WEBHOOK_SHARED_TOKEN", "super-secret")
    # Reload settings cache
    from app.config import get_settings

    get_settings.cache_clear()

    r = client.get("/webhooks/qkonnect/pre", params={"call_id": "z"})
    assert r.status_code == 401

    r = client.get(
        "/webhooks/qkonnect/pre",
        params={"call_id": "z"},
        headers={"X-Webhook-Token": "super-secret"},
    )
    assert r.status_code == 200

    # Reset
    monkeypatch.setenv("WEBHOOK_SHARED_TOKEN", "")
    get_settings.cache_clear()
