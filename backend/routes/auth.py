from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.config import COOKIE_NAME, COOKIE_SECURE, JWT_EXPIRE_MINUTES
from backend.database import get_db
from backend.deps import current_user
from backend.models import User
from backend.responses import ok
from backend.schemas.auth import ChangePasswordIn, LoginIn, RegisterIn
from backend.security import check_password, create_token, hash_password

router = APIRouter(prefix="/auth", tags=["auth"])

# The same flags must be used to set and to delete the cookie.
COOKIE_FLAGS = {"httponly": True, "secure": COOKIE_SECURE, "samesite": "strict", "path": "/"}


def user_out(user: User) -> dict:
    return {"id": user.id, "email": user.email, "role": user.role}


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=body.email).first():
        raise HTTPException(400, "Email already registered")
    user = User(email=body.email, password_hash=hash_password(body.password), role="user")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # same email registered at the same moment
        db.rollback()
        raise HTTPException(400, "Email already registered")
    return ok(user_out(user), "Registered", 201)


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=body.email).first()
    if not user or not check_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    response = ok(user_out(user), "Logged in")
    response.set_cookie(COOKIE_NAME, create_token(user.id, user.role), max_age=JWT_EXPIRE_MINUTES * 60, **COOKIE_FLAGS)
    return response


@router.post("/logout")
def logout():
    response = ok(None, "Logged out")
    response.delete_cookie(COOKIE_NAME, **COOKIE_FLAGS)
    return response


@router.get("/me")
def me(user: User = Depends(current_user)):
    return ok(user_out(user))


@router.post("/change-password")
def change_password(body: ChangePasswordIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not check_password(body.old_password, user.password_hash):
        raise HTTPException(400, "Old password is incorrect")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return ok(None, "Password changed")
