import json
import logging
import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Request, Response
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr

from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SESSION_COOKIE = "wc_session"


# ------------------------------------------------------------------ #
# File helpers                                                         #
# ------------------------------------------------------------------ #

def _read_json(filepath: str) -> list:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_json(filepath: str, data) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# Session / user helpers                                               #
# ------------------------------------------------------------------ #

def get_current_user(request: Request) -> dict | None:
    """Read session token from cookie and validate against sessions.json."""
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    sessions = _read_json(settings.SESSIONS_FILE)
    now = datetime.utcnow().isoformat()
    session = next(
        (s for s in sessions if s["token"] == token and s["expires_at"] > now),
        None,
    )
    if not session:
        return None
    users = _read_json(settings.USERS_FILE)
    user = next((u for u in users if u["id"] == session["user_id"]), None)
    return user


def _create_session(user_id: str) -> str:
    token = uuid.uuid4().hex + uuid.uuid4().hex
    expires_at = (
        datetime.utcnow() + timedelta(seconds=settings.SESSION_MAX_AGE)
    ).isoformat()
    session = {
        "token": token,
        "user_id": user_id,
        "created_at": datetime.utcnow().isoformat(),
        "expires_at": expires_at,
    }
    sessions = _read_json(settings.SESSIONS_FILE)
    sessions.append(session)
    _write_json(settings.SESSIONS_FILE, sessions)
    return token


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=settings.SESSION_MAX_AGE,
        httponly=True,
        samesite="lax",
    )


# ------------------------------------------------------------------ #
# Schemas                                                              #
# ------------------------------------------------------------------ #

class SignupRequest(BaseModel):
    email: str
    name: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


# ------------------------------------------------------------------ #
# Routes                                                               #
# ------------------------------------------------------------------ #

@router.post("/signup")
async def signup(body: SignupRequest, response: Response):
    email = body.email.lower().strip()
    name = body.name.strip()
    password = body.password

    if not email or not name or not password:
        raise HTTPException(status_code=400, detail="All fields are required")
    if len(password) < 6:
        raise HTTPException(
            status_code=400, detail="Password must be at least 6 characters"
        )

    users = _read_json(settings.USERS_FILE)
    if any(u["email"] == email for u in users):
        raise HTTPException(status_code=409, detail="Email already registered")

    user_id = uuid.uuid4().hex
    password_hash = pwd_context.hash(password)
    user = {
        "id": user_id,
        "email": email,
        "name": name,
        "password_hash": password_hash,
        "created_at": datetime.utcnow().isoformat(),
    }
    users.append(user)
    try:
        _write_json(settings.USERS_FILE, users)
    except Exception as e:
        logger.error(f"Failed to save user: {e}")
        raise HTTPException(status_code=500, detail="Failed to create account")

    token = _create_session(user_id)
    _set_session_cookie(response, token)

    return {
        "user": {"id": user_id, "email": email, "name": name},
        "message": "Account created successfully",
    }


@router.post("/login")
async def login(body: LoginRequest, response: Response):
    email = body.email.lower().strip()
    password = body.password

    users = _read_json(settings.USERS_FILE)
    user = next((u for u in users if u["email"] == email), None)

    if not user or not pwd_context.verify(password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = _create_session(user["id"])
    _set_session_cookie(response, token)

    return {
        "user": {"id": user["id"], "email": user["email"], "name": user["name"]},
        "message": "Logged in successfully",
    }


@router.post("/logout")
async def logout(request: Request, response: Response):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        sessions = _read_json(settings.SESSIONS_FILE)
        sessions = [s for s in sessions if s["token"] != token]
        try:
            _write_json(settings.SESSIONS_FILE, sessions)
        except Exception as e:
            logger.error(f"Failed to remove session: {e}")
    response.delete_cookie(SESSION_COOKIE)
    return {"message": "Logged out successfully"}


@router.get("/me")
async def me(request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return {
        "id": user["id"],
        "email": user["email"],
        "name": user["name"],
        "created_at": user.get("created_at", ""),
    }
