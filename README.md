# cloud — Qkonnect Agent App

Android agent app + FastAPI backend that integrates with Qkonnect's cloud telephony platform.

## Architecture

```
 [Android app] ──HTTPS (JWT)──▶ [FastAPI backend] ──HTTPS (api_key)──▶ Qkonnect Click2Call
                                        ▲
                                        │ 4 CRM webhooks (Pre / Get Agent / Answer / Post)
                                        │
                                    Qkonnect
```

The API key is held **only** by the backend; the Android app never sees it.

## Features (M1)

- PIN-based agent login (JWT session)
- Admin: create agents, assign Qkonnect extension + DID (virtual number) + mobile
- Place outbound call via Click2Call (backend proxies to `ctc-makecall-global.php`)
- Receive all 4 Qkonnect CRM webhooks and persist CDRs
- Call history per agent with recording URL playback

## Roadmap

- **M2** — True softphone audio via [Linphone SDK](https://www.linphone.org/technical-corner/liblinphone), contingent on Qkonnect providing SIP credentials.
- **M3** — Push notifications for incoming calls (Firebase), full-screen ringing UI.
- **M4** — Hold / mute / transfer / conference in-app.

## Repos

- [`backend/`](./backend) — FastAPI + SQLite (Postgres-ready)
- [`android/`](./android) — Kotlin + Jetpack Compose, min SDK 24

See each folder's README for setup.
