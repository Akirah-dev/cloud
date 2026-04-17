# Qkonnect Agent Backend

FastAPI service that:

- Authenticates agents with a PIN (JWT session).
- Provides an admin API to create agents + assign Qkonnect extension / DID / mobile.
- Proxies **Click-to-Call** through `ctc-makecall-global.php` so the API key never leaves the server.
- Receives Qkonnect's 4 CRM webhooks (Pre / Get Agent / Answer / Post) and builds the CDR per call, including the recording URL.
- Exposes per-agent call history to the Android app.

## Quickstart

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env                 # edit QKONNECT_API_KEY
uvicorn app.main:app --reload
```

Default bootstrap admin is `Admin` / PIN `1234` (changeable via env).
Visit http://localhost:8000/docs for the interactive API.

## Endpoints

| Method | Path                                | Auth        | Purpose |
| ------ | ----------------------------------- | ----------- | ------- |
| POST   | `/auth/login`                       | —           | Name + PIN → JWT |
| GET    | `/auth/me`                          | agent       | Current agent profile |
| GET    | `/agents`                           | admin       | List agents |
| POST   | `/agents`                           | admin       | Create agent (with extension / DID / mobile) |
| PATCH  | `/agents/{id}`                      | admin       | Update agent |
| DELETE | `/agents/{id}`                      | admin       | Delete agent |
| POST   | `/calls`                            | agent       | Place Click-to-Call (customer_number) |
| GET    | `/calls`                            | agent       | List call history (admin can `?all_agents=true`) |
| GET    | `/calls/{id}`                       | agent       | Call detail + recording URL |
| GET/POST | `/webhooks/qkonnect/pre`          | webhook tok | Pre-CRM hook |
| GET/POST | `/webhooks/qkonnect/get-agent`    | webhook tok | Route-to-agent hook |
| GET/POST | `/webhooks/qkonnect/answer`       | webhook tok | Agent-answer hook |
| GET/POST | `/webhooks/qkonnect/post`         | webhook tok | Final CDR hook (recording URL) |

Webhook endpoints accept `GET`, form `POST`, and `POST JSON` — pick any one in the Qkonnect admin panel.
If `WEBHOOK_SHARED_TOKEN` is set, Qkonnect must send it in the `X-Webhook-Token` header.

## Configuring Qkonnect

In the Qkonnect CRM integration panel, point each hook at the corresponding endpoint:

```
Pre CRM API           https://<your-host>/webhooks/qkonnect/pre
Get Agent CRM API     https://<your-host>/webhooks/qkonnect/get-agent
Agent Answer CRM API  https://<your-host>/webhooks/qkonnect/answer
POST CRM API          https://<your-host>/webhooks/qkonnect/post
```

Map Qkonnect's parameter names to these names (the backend accepts several common aliases):

| Qkonnect field        | Our parameter name (recommended) |
| --------------------- | -------------------------------- |
| Caller Number         | `caller_number`                  |
| Destination / DID     | `destination_number`             |
| Call ID               | `call_id`                        |
| Agent Number          | `agent_number`                   |
| Agent Name / Id       | `agent_name`                     |
| Virtual Number        | `virtual_number`                 |
| Call Start Time       | `call_start_time`                |
| Call End Time         | `call_end_time`                  |
| Call Pickup Time      | `call_pickup_time`               |
| Call Hangup Time      | `call_hangup_time`               |
| Total Call Duration   | `total_call_duration`            |
| IVR Duration          | `ivr_duration`                   |
| Call Transfer Dur.    | `call_transfer_duration`         |
| Call Action           | `call_action`                    |
| Last Key Pressed      | `last_key_pressed`               |
| DTMF Details          | `dtmf_details`                   |
| Call Recording URL    | `call_recording_url`             |
| Call Conference UID   | `call_conference_uid`            |

## Testing

```bash
pytest
ruff check .
```

## Deployment

`Dockerfile` is production-ready. Works on Fly.io, Render, Railway, or any container host.
SQLite by default — switch `DATABASE_URL` to Postgres for production.
