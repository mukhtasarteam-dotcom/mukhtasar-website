from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from lib.db import db
from lib.security import SESSION_COOKIE, create_admin_session, get_admin_session, token_hash, verify_password
from models.auth import AdminLoginRequest, AdminSession


router = APIRouter(prefix="/auth/admin", tags=["admin-auth"])


@router.post("/login", response_model=AdminSession)
async def admin_login(payload: AdminLoginRequest, request: Request, response: Response) -> AdminSession:
    email = payload.email.casefold()
    recent_failures = await db.login_attempts.count_documents(
        {"email": email, "created_at": {"$gt": datetime.now(timezone.utc) - timedelta(minutes=15)}}
    )
    if recent_failures >= 10:
        raise HTTPException(status_code=429, detail="Too many login attempts")
    admin = await db.admins.find_one({"email": email})
    if not admin or not verify_password(payload.password, admin["password_hash"]):
        await db.login_attempts.insert_one({"email": email, "created_at": datetime.now(timezone.utc)})
        raise HTTPException(status_code=401, detail="Invalid administrator credentials")
    await create_admin_session(response, request, email)
    return AdminSession(authenticated=True, email=email)


@router.get("/session", response_model=AdminSession)
async def admin_session(session=Depends(get_admin_session)) -> AdminSession:
    return AdminSession(authenticated=True, email=session["email"])


@router.post("/logout")
async def admin_logout(response: Response, session=Depends(get_admin_session)) -> dict[str, bool]:
    await db.admin_sessions.delete_one({"_id": session["_id"]})
    response.delete_cookie(SESSION_COOKIE)
    return {"success": True}