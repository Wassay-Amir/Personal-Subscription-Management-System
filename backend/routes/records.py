"""Subscriptions ("records"). Each user only sees and changes their own."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.deps import current_user
from backend.models import Record, User
from backend.responses import ok
from backend.schemas.record import RecordIn
from backend.security import decrypt, encrypt

router = APIRouter(prefix="/records", tags=["records"])


def record_out(r: Record) -> dict:
    return {
        "id": r.id,
        "name": r.name,
        "price": float(r.price),
        "billing_cycle": r.billing_cycle,
        "renewal_date": r.renewal_date.isoformat(),
        "status": r.status,
        "phone": decrypt(r.phone_enc),  # stored encrypted, returned decrypted
    }


def own_record(db: Session, user: User, record_id: int) -> Record:
    r = db.get(Record, record_id)
    if r is None or r.user_id != user.id:  # someone else's record looks the same as a missing one
        raise HTTPException(404, "Record not found")
    return r


def apply(r: Record, body: RecordIn) -> None:
    r.name = body.name
    r.price = body.price
    r.billing_cycle = body.billing_cycle
    r.renewal_date = body.renewal_date
    r.status = body.status
    r.phone_enc = encrypt(body.phone)


@router.post("", status_code=201)
def create_record(body: RecordIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = Record(user_id=user.id)
    apply(r, body)
    db.add(r)
    db.commit()
    return ok(record_out(r), "Created", 201)


@router.get("")
def list_records(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Record).filter_by(user_id=user.id).order_by(Record.renewal_date, Record.id).all()
    return ok([record_out(r) for r in rows])


@router.get("/{record_id}")
def get_record(record_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return ok(record_out(own_record(db, user, record_id)))


@router.put("/{record_id}")
def update_record(record_id: int, body: RecordIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = own_record(db, user, record_id)
    apply(r, body)
    db.commit()
    return ok(record_out(r), "Updated")


@router.delete("/{record_id}")
def delete_record(record_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(own_record(db, user, record_id))
    db.commit()
    return ok(None, "Deleted")
