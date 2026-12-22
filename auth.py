"""Authentication module for Ergatta proxy - handles JWT token generation for local users."""

import jwt
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Config
JWT_SECRET = "ergatta-local-dev-secret-key"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_DAYS = 365

# Load users from JSON file
SCRIPT_DIR = Path(__file__).parent
USERS_FILE = SCRIPT_DIR / "data" / "users.json"


def load_users():
    """Load users from data/users.json"""
    if USERS_FILE.exists():
        with open(USERS_FILE) as f:
            return json.load(f)
    return []


def find_user_by_email(email: str):
    """Case-insensitive email lookup"""
    email_lower = email.lower()
    for user in load_users():
        if user["email"].lower() == email_lower:
            return user
    return None


def create_jwt(user_id: int, username: str) -> str:
    """Generate JWT token matching Ergatta's format"""
    now = datetime.now(timezone.utc)
    payload = {
        "UserID": user_id,
        "Username": username,
        "PartnerClaims": None,
        "exp": now + timedelta(days=JWT_EXPIRATION_DAYS),
        "iat": now,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def handle_login(request_body: str) -> tuple[int, dict]:
    """
    Handle POST /auth/login request.
    Returns (status_code, response_dict)
    """
    try:
        data = json.loads(request_body)
        email = data.get("email", "")
    except json.JSONDecodeError:
        return 400, {"message": "invalid request", "data": None}

    user = find_user_by_email(email)
    if not user:
        return 401, {"message": "user not found", "data": None}

    token = create_jwt(user["id"], user["username"])

    return 200, {
        "message": "ok",
        "data": {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user["id"],
            "username": user["username"]
        }
    }
