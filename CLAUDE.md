# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a mitmproxy addon that intercepts and responds to Ergatta rower API requests, enabling offline use. The rower is configured to use the proxy, which handles all HTTPS traffic automatically.

## Commands

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Run proxy (development)
mitmdump -s ergatta_proxy.py

# Run proxy (with web interface for debugging)
mitmweb -s ergatta_proxy.py

# Run proxy (listen on specific port)
mitmdump -s ergatta_proxy.py --listen-port 8080
```

## Architecture

**Root Files:**
- `ergatta_proxy.py` - Main mitmproxy addon (intercepts requests, returns canned/dynamic responses)
- `auth.py` - Authentication module (JWT generation, user lookup, login handling)
- `ergatta_db.py` - Database helper functions (workout session CRUD)
- `find_file_regex.py` - File matching utility (finds JSON responses by path pattern)

**Data Layer:**
- `data/responses/` - Canned JSON responses for API endpoints
- `data/users.json` - User seed data
- `data/workouts/Ergatta_workouts.json` - Full workout catalog (8MB, local only, gitignored)
- `data/examples/` - Placeholder user, account and CDN metadata files
- `data/workout_history/` - Historical workout data

**Database:**
- `ergatta.db` - SQLite database (created automatically)

## Multi-Domain Handling

The rower communicates with six domains, all handled by the proxy:

| Domain | Purpose |
|--------|---------|
| `api.ergatta.com` | Main API - auth, workouts, results |
| `appupdates.ergatta.com` | App update checks |
| `sdk.iad-05.braze.com` | Braze analytics/push SDK |
| `firebaselogging-pa.googleapis.com` | Firebase logging |
| `images.ergatta.com` | Profile image hosting metadata |
| `api.ipdata.co` | Timezone lookup |

Since mitmproxy handles all traffic as a proxy, no DNS redirect is needed - the rower just needs to be configured to use the proxy.

## How It Works

1. Rower sends HTTPS request to target domain (e.g., `api.ergatta.com`)
2. mitmproxy intercepts the request
3. Addon checks if we have a matching response:
   - Authentication: `POST /auth/login` generates fresh JWT tokens via `auth.py`
   - Static responses: JSON files in `data/responses/` matched by path
   - Dynamic responses: Workout creation/updates handled by `ergatta_db.py`
4. Addon returns fabricated response, never forwarding to real server

## Authentication

The proxy generates fresh JWT tokens for users defined in `data/users.json`. This bypasses expired token issues without needing real Ergatta credentials.

**How login works:**
1. Rower sends `POST /auth/login` with email in request body
2. `auth.py` looks up user by email (case-insensitive) in `data/users.json`
3. Generates a JWT token valid for 365 days with claims: `UserID`, `Username`, `PartnerClaims`, `exp`, `iat`
4. Returns token with user info (password is ignored - any value works)

**Adding new users:**
1. Add user to `data/users.json` with required fields: `id`, `email`, `username`, `first_name`, `last_name`, `account_id`
2. Create corresponding response files in `data/responses/` (e.g., `_users_{id}.json`, `_accounts_{account_id}_*.json`)

## Response Matching

The addon converts request paths to filenames:
- `/health` → `_health.json`
- `/users/1001` → `_users_1001.json`
- `/accounts/5001/feature_flags` → `_accounts_5001_feature_flags.json`

Files are searched in the current working directory (run from project root).

## Rower Startup Sequence

The rower calls these endpoints during startup:

1. `GET /health` - Health check
2. `POST /auth/login` - Authentication
3. `GET /users/{id}` - User profile
4. `GET /accounts/{id}` - Account info
5. `GET /accounts/{id}/feature_flags` - Premium features
6. `GET /calibrated` - Calibration status
7. `GET /workout_history` - Previous workouts
8. `GET /favorite_workouts` - Favorites
9. `GET /deleted_workouts` - Deleted items
10. `PATCH /milestones` - Milestone sync
11. `GET /workouts` - Workout catalog

All endpoints must return valid responses for the rower to proceed.

## Key Design Decisions

**Proxy vs DNS Redirect**: Using mitmproxy as a forward proxy is simpler than DNS redirect + custom server because:
- mitmproxy handles SSL/TLS automatically (generates certs on the fly)
- No need for multi-domain SAN certificates
- Single point of configuration on the rower

**Response Strategy**:
- Authentication generates fresh JWT tokens dynamically (no expired token issues)
- Static endpoints use canned JSON files (easy to capture and update)
- Workout results use SQLite for persistence across sessions

## SSL/Certificate Setup

mitmproxy generates its own CA certificate. To make the rower trust it:

1. Start mitmproxy once to generate `~/.mitmproxy/mitmproxy-ca-cert.pem`
2. Copy the CA cert to the rower
3. Install as system trusted certificate (requires root)

## Data Files

**`data/responses/*.json`** - Canned API responses captured from real server

**`data/users.json`** - Seed file for known users:
```json
[
  {"id": 1001, "email": "...", "username": "ExampleRower", "first_name": "Example", "last_name": "Rower", "account_id": 5001}
]
```

**`data/workouts/Ergatta_workouts.json`** - Full workout catalog (8MB, local only, gitignored)

## Reference Documentation

- `docs/API_ENDPOINTS.md` - Complete endpoint reference from decompiled APK
- `docs/BURP_ANALYSIS.md` - Captured request/response examples

## Lessons for AI-Assisted Development

1. **"Working" beats "elegant"** - If a solution works, resist the urge to refactor it into something more complex, even if the AI suggests it

2. **Challenge AI criticism** - When an AI calls code "clunky" or suggests improvements, ask it to justify the criticism with specifics

3. **Beware the complexity trap** - AI models are trained on enterprise patterns and may suggest enterprise-grade solutions for simple problems

4. **AI doesn't understand operational cost** - The FastAPI approach would have required ongoing DNS maintenance, certificate renewal, and more moving parts

5. **Ask "what problem does this solve?"** - The mitmproxy solution had no actual problems; the AI invented problems to justify its preferred architecture
