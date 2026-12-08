from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.deps import require_admin
from backend.models import User
from backend.responses import ok

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    return ok([{"id": u.id, "email": u.email, "role": u.role} for u in users])
