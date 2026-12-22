#!/usr/bin/env python3
"""
Generate proxy-compatible JWT tokens for the rower's Sessions table.

This script generates HS256 tokens signed with the proxy's secret key,
replacing the old RS256 tokens that were signed by Ergatta's server.

Usage:
    python generate_session_tokens.py

Output:
    SQL UPDATE statements to run on the rower's seaborn.db
"""

import jwt
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Must match auth.py
JWT_SECRET = "ergatta-local-dev-secret-key"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_DAYS = 365

# Load users from data/users.json
SCRIPT_DIR = Path(__file__).parent
USERS_FILE = SCRIPT_DIR / "data" / "users.json"


def load_users():
    """Load users from data/users.json"""
    if USERS_FILE.exists():
        with open(USERS_FILE) as f:
            return json.load(f)
    return []


def generate_token(user_id: int, username: str) -> tuple[str, int]:
    """
    Generate a JWT token and expiration timestamp.
    Returns (token, expiration_ms)
    """
    now = datetime.now(timezone.utc)
    exp = now + timedelta(days=JWT_EXPIRATION_DAYS)

    payload = {
        "UserID": user_id,
        "Username": username,
        "PartnerClaims": None,
        "exp": exp,
        "iat": now,
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    exp_ms = int(exp.timestamp() * 1000)

    return token, exp_ms


def main():
    users = load_users()

    if not users:
        print("ERROR: No users found in data/users.json")
        return

    print("=" * 70)
    print("Proxy-Compatible JWT Tokens for Sessions Table")
    print("=" * 70)
    print()
    print("Run these SQL statements on the rower:")
    print()
    print("  adb shell")
    print("  sqlite3 /data/data/com.ergatta.seaborn/databases/seaborn.db")
    print()
    print("-" * 70)
    print()

    for user in users:
        token, exp_ms = generate_token(user["id"], user["username"])

        print(f"-- {user['username']} (id={user['id']}, email={user['email']})")
        print(f"UPDATE Sessions SET token='{token}', expiresAt={exp_ms} WHERE id={user['id']};")
        print()

    print("-" * 70)
    print()
    print("After updating, restart the app:")
    print()
    print("  am force-stop com.ergatta.seaborn")
    print("  am start -n com.ergatta.seaborn/.SeabornActivity")
    print()
    print("=" * 70)

    # Also output a combined command for easier copy/paste
    print()
    print("QUICK COPY - All commands in one block:")
    print()

    for user in users:
        token, exp_ms = generate_token(user["id"], user["username"])
        print(f"sqlite3 /data/data/com.ergatta.seaborn/databases/seaborn.db \"UPDATE Sessions SET token='{token}', expiresAt={exp_ms} WHERE id={user['id']};\"")

    print()


if __name__ == "__main__":
    main()
