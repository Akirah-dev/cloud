# Qkonnect Agent — Android App

Kotlin + Jetpack Compose agent softphone app for [Qkonnect](https://qkonnect.io/) cloud telephony.

## Features (M1)

- **PIN Login** — Agents sign in with name + PIN; JWT stored in EncryptedSharedPreferences.
- **Dialpad** — Tap to dial a customer number; places call via backend's Click-to-Call proxy.
- **Call History** — Lists completed calls (CDR from Qkonnect webhooks), play recording via external player.
- **Admin Panel** — Create / delete agents; assign Qkonnect extension, DID, and mobile per agent.

## Architecture

```
LoginScreen ──▶ DialpadScreen ──▶ POST /calls ──▶ Backend ──▶ Qkonnect CTC
                 CallHistoryScreen ──▶ GET /calls ──▶ Backend (CDR from webhooks)
                 AdminScreen ──▶ POST/GET/DELETE /agents ──▶ Backend
```

All network calls go through a single Retrofit `ApiService`, authenticated by OkHttp `AuthInterceptor`
that injects the JWT header. Hilt manages DI.

## Setup

### Prerequisites
- Android Studio Hedgehog (2024+) or later
- JDK 17
- Android SDK 35

### Build
1. Open `android/` in Android Studio.
2. Copy `local.properties.example` → `local.properties` and set `BACKEND_URL`.
3. Sync Gradle, then **Run** on device/emulator.

### Configuring the backend URL
In `app/build.gradle.kts`:
```kotlin
buildConfigField("String", "BACKEND_URL", "\"https://your-backend.fly.dev\"")
```
Or override at build time:
```bash
./gradlew assembleDebug -PBACKEND_URL=http://10.0.2.2:8000
```

## Roadmap

- **M2** — Linphone SDK integration for true SIP softphone audio (pending Qkonnect SIP creds).
- **M3** — Firebase push notifications for inbound calls.
- **M4** — In-app recording playback with ExoPlayer.
- **M5** — Contacts import + favorites.
