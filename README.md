# Smart Rower Server

A mitmproxy addon that stands in for the Ergatta rower's cloud API, so I can use my own rower offline.

I worked out the API by decompiling the rower's Android app and capturing its traffic with Burp Suite. The addon answers the rower's requests locally and stores workout results in SQLite. The endpoint reference is in `docs/API_ENDPOINTS.md` and the traffic notes are in `docs/BURP_ANALYSIS.md`.

This project is not affiliated with Ergatta.

## How It Works

Instead of running a custom server with complex DNS redirects and SSL certificates, this project uses mitmproxy as a forward proxy. The rower is configured to send all traffic through the proxy, which intercepts requests and returns appropriate responses.

**Benefits:**
- mitmproxy handles SSL automatically (no multi-domain certificates needed)
- No DNS configuration required
- Single proxy configuration on the rower
- Easy to debug with mitmweb interface

## Status

Working, tested with simulated requests:
- Login, user profile, account info, feature flags and calibration
- Creating custom workouts (Open Row Intervals)
- Saving workout results and intervals to SQLite (not yet tested on the rower since the last fix)

Not implemented yet (these return 404):
- `GET /workouts` (workout catalog)
- `GET /workout_history`
- `GET /favorite_workouts`
- `GET /deleted_workouts`
- `PATCH /milestones`

Calibration uses a single record shared by all users, and completed workouts are not added to it.

## Quick Start

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Copy the example user and account files (-n keeps existing files)
cp -rn data/examples/. data/

# Run the proxy
mitmdump -s ergatta_proxy.py
```

## Domains Handled

The rower communicates with multiple domains. The proxy intercepts all of them:

| Domain | Purpose |
|--------|---------|
| `api.ergatta.com` | Main API - auth, workouts, results |
| `appupdates.ergatta.com` | App update checks |
| `sdk.iad-05.braze.com` | Braze analytics and push notifications |
| `firebaselogging-pa.googleapis.com` | Firebase/Google logging |
| `images.ergatta.com` | Profile image hosting metadata |
| `api.ipdata.co` | Timezone lookup |

## Rower Setup

### 1. Install mitmproxy CA Certificate

The rower needs to trust mitmproxy's CA certificate:

1. Start mitmproxy once to generate the CA cert:
   ```bash
   mitmdump  # Press Ctrl+C after it starts
   ```

2. The CA cert is at `~/.mitmproxy/mitmproxy-ca-cert.pem`

3. Copy to rower and install as system trusted certificate:
   ```bash
   # Hash the certificate
   openssl x509 -hash -noout -in mitmproxy-ca-cert.pem
   # Output: e.g., "c8750f0d"

   # On rower (requires root):
   cp mitmproxy-ca-cert.pem /system/etc/security/cacerts/<hash>.0
   chmod 644 /system/etc/security/cacerts/<hash>.0
   ```

4. Verify it appears in Settings > Security > Trusted Credentials > System

### 2. Configure Proxy on Rower

Configure the rower's WiFi network to use your proxy server:

1. Connect to your WiFi network on the rower
2. Edit the network settings
3. Set proxy to "Manual"
4. Enter your server's IP address and port (default: 8080)

### 3. Run the Proxy

On your server (Raspberry Pi, desktop, etc.):

```bash
cd smart_rower_server
source .venv/bin/activate
mitmdump -s ergatta_proxy.py --listen-host 0.0.0.0 --listen-port 8080
```

For debugging with web interface:
```bash
mitmweb -s ergatta_proxy.py --listen-host 0.0.0.0 --listen-port 8080 --web-host 0.0.0.0
```

## Authentication

The proxy generates fresh JWT tokens for users defined in `data/users.json`, bypassing expired token issues.

**How it works:**
- `POST /auth/login` requests are handled by `auth.py`
- User is looked up by email (case-insensitive)
- A JWT token valid for 365 days is generated and returned
- Password is ignored - any value works (this is offline-only)

**Test with curl:**
```bash
curl -x localhost:8080 -X POST https://api.ergatta.com/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"anything"}'
```

## Data Files

### Response Files

Canned JSON responses are stored in `data/responses/`. The proxy matches request paths to filenames:
- `/health` → `_health.json`
- `/users/1001` → `_users_1001.json`

### Workout Catalog

The workout catalog is Ergatta's content and is not included in this repo. The proxy does not serve it yet.

### User Data

Known users are defined in `data/users.json`:
```json
[
  {"id": 1001, "email": "user@example.com", "username": "ExampleRower", "first_name": "Example", "last_name": "Rower", "account_id": 5001}
]
```

The real user, account and CDN metadata files are gitignored. `data/examples/` has placeholder versions with the same structure (user 1001, account 5001). To use your own account, replace the IDs in both the filenames and the file contents. The values in the user profile are made up, and the key in `_update_cdn_metadata.json` is a placeholder string.

To add a new user:
1. Add their info to `data/users.json`
2. Create corresponding response files in `data/responses/` (`_users_{id}.json`, and `_accounts_{account_id}.json` and `_accounts_{account_id}_feature_flags.json` for a new account)

## Database

Workout results, intervals, calibration and custom workouts are stored in `ergatta.db` (SQLite). It is created automatically in the directory the proxy is started from, so run it from the project root.

## Troubleshooting

### Rower shows connection error

1. Verify proxy is running and reachable: `curl -x http://<server>:8080 http://example.com`
2. Check mitmproxy logs for incoming requests
3. Verify CA certificate is installed correctly on rower

### Certificate errors

The mitmproxy CA must be installed as a **system** certificate, not a user certificate. This requires root access to the rower.

### Missing responses

If you see 404 errors in the proxy logs, add the corresponding JSON response file to `data/responses/`. The endpoints listed under Status are known to be missing.

### Login fails

Verify the user's email exists in `data/users.json`. The email lookup is case-insensitive.

## Development

### Run with Web Interface

```bash
mitmweb -s ergatta_proxy.py
```

Then open http://localhost:8081 to see all intercepted traffic.

### Capture Real Responses

To capture responses from the real Ergatta server:

1. Temporarily disable the addon
2. Run mitmproxy in transparent mode
3. Make requests from the rower
4. Save responses to `data/responses/`

## License

MIT, see `LICENSE`.
