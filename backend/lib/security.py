import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from fastapi import Cookie, HTTPException, Request, Response

from lib.db import db


SESSION_COOKIE = "mkhtasar_admin_session"
ANON_COOKIE = "mkhtasar_visitor"
SESSION_MAX_AGE = 60 * 60 * 24


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, encoded_salt, encoded_digest = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.urlsafe_b64decode(encoded_salt.encode())
        expected = base64.urlsafe_b64decode(encoded_digest.encode())
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(iterations))
        return hmac.compare_digest(candidate, expected)
    except (ValueError, TypeError):
        return False


def token_hash(value: str) -> str:
    secret = os.environ["SESSION_SECRET"].encode()
    return hmac.new(secret, value.encode(), hashlib.sha256).hexdigest()


def request_fingerprint(request: Request, visitor_id: str) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    ip = forwarded.split(",")[0].strip() or (request.client.host if request.client else "unknown")
    user_agent = request.headers.get("user-agent", "unknown")[:200]
    return token_hash(f"{visitor_id}:{ip}:{user_agent}")


def set_visitor_cookie(response: Response, visitor_id: str, request: Request) -> None:
    secure = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(
        ANON_COOKIE,
        visitor_id,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        secure=secure,
        samesite="lax",
    )


async def get_admin_session(
    mkhtasar_admin_session: str | None = Cookie(default=None),
) -> Dict[str, Any]:
    if not mkhtasar_admin_session:
        raise HTTPException(status_code=401, detail="Admin authentication required")
    session = await db.admin_sessions.find_one(
        {
            "token_hash": token_hash(mkhtasar_admin_session),
            "expires_at": {"$gt": datetime.now(timezone.utc)},
        }
    )
    if not session:
        raise HTTPException(status_code=401, detail="Admin session is invalid or expired")
    return session


async def create_admin_session(response: Response, request: Request, email: str) -> None:
    raw_token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    await db.admin_sessions.insert_one(
        {
            "token_hash": token_hash(raw_token),
            "email": email,
            "role": "admin",
            "created_at": now,
            "expires_at": now + timedelta(seconds=SESSION_MAX_AGE),
        }
    )
    secure = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie(
        SESSION_COOKIE,
        raw_token,
        max_age=SESSION_MAX_AGE,
        httponly=True,
        secure=secure,
        samesite="strict",
    )


async def initialize_admin() -> None:
    email = os.environ["ADMIN_EMAIL"].casefold()
    await db.admins.update_one(
        {"email": email},
        {
            "$setOnInsert": {
                "email": email,
                "password_hash": os.environ["ADMIN_PASSWORD_HASH"],
                "role": "admin",
                "created_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    await db.admins.create_index("email", unique=True)
    await db.admin_sessions.create_index("expires_at", expireAfterSeconds=0)
    await db.ratings.create_index([("universe_id", 1), ("actor_hash", 1)], unique=True)
    await db.comments.create_index([("universe_id", 1), ("created_at", -1)])