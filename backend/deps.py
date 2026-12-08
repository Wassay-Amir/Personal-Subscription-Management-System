"""Checks used by protected routes: 401 = not logged in, 403 = logged in but not allowed."""
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from backend.config import COOKIE_NAME
from backend.database import get_db
from backend.models import User
from backend.security import read_token


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(401, "Not logged in")
    user_id = read_token(token)
    if user_id is None:
        raise HTTPException(401, "Session expired, please log in again")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(401, "User no longer exists")
    return user


def require_admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Admin only")
    return user
