import os, socket
from datetime import datetime, timedelta, timezone
import bcrypt, jwt
from cryptography.fernet import Fernet
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, text, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

load_dotenv()
JWT_SECRET = os.environ["JWT_SECRET"]
fernet = Fernet(os.environ["FERNET_KEY"].encode())
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase): pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(10), default="user")

class Record(Base):
    __tablename__ = "records"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float]
    billing_cycle: Mapped[str] = mapped_column(String(20))
    renewal_date: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(20), default="active")
    phone_enc: Mapped[str] = mapped_column(String(300))

Base.metadata.create_all(engine)
app = FastAPI()

def ok(data=None, msg="OK", code=200):
    return JSONResponse({"success": True, "message": msg, "data": data}, status_code=code)

@app.exception_handler(RequestValidationError)
async def v_handler(req, exc):
    return JSONResponse({"success": False, "message": "Invalid input", "data": exc.errors()[:3] and [e["msg"] for e in exc.errors()]}, status_code=400)

@app.exception_handler(HTTPException)
async def h_handler(req, exc):
    return JSONResponse({"success": False, "message": exc.detail, "data": None}, status_code=exc.status_code)

@app.exception_handler(Exception)
async def e_handler(req, exc):
    import traceback; traceback.print_exception(type(exc), exc, exc.__traceback__)
    return JSONResponse({"success": False, "message": "Internal server error", "data": None}, status_code=500)
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# ---------- schemas ----------
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
class LoginIn(BaseModel):
    email: EmailStr
    password: str
class PwIn(BaseModel):
    old_password: str
    new_password: str = Field(min_length=8, max_length=72)
class RecordIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(ge=0)
    billing_cycle: str = Field(pattern="^(monthly|yearly|weekly)$")
    renewal_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    status: str = Field(default="active", pattern="^(active|cancelled|expired)$")
    phone: str = Field(pattern=r"^\+?\d{7,15}$")

# ---------- auth helpers ----------
def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("token")
    if not token: raise HTTPException(401, "Not logged in")
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, int(data["sub"]))
    if not user: raise HTTPException(401, "User not found")
    return user

def require_admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin": raise HTTPException(403, "Admin only")
    return user

def rec_out(r: Record):
    return {"id": r.id, "name": r.name, "price": r.price, "billing_cycle": r.billing_cycle,
            "renewal_date": r.renewal_date, "status": r.status,
            "phone": fernet.decrypt(r.phone_enc.encode()).decode()}

# ---------- auth routes ----------
@app.post("/api/v1/auth/register")
def register(b: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=b.email).first(): raise HTTPException(400, "Email already registered")
    u = User(email=b.email, role="user",
             password_hash=bcrypt.hashpw(b.password.encode(), bcrypt.gensalt()).decode())
    db.add(u); db.commit()
    return ok({"id": u.id, "email": u.email}, "Registered", 201)

@app.post("/api/v1/auth/login")
def login(b: LoginIn, response: Response, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(email=b.email).first()
    if not u or not bcrypt.checkpw(b.password.encode(), u.password_hash.encode()):
        raise HTTPException(401, "Invalid credentials")
    exp = datetime.now(timezone.utc) + timedelta(minutes=30)
    token = jwt.encode({"sub": str(u.id), "role": u.role, "exp": exp}, JWT_SECRET, algorithm="HS256")
    r = ok({"email": u.email, "role": u.role}, "Logged in")
    r.set_cookie("token", token, httponly=True, secure=COOKIE_SECURE, samesite="strict", max_age=1800)
    return r

@app.post("/api/v1/auth/logout")
def logout():
    r = ok(None, "Logged out"); r.delete_cookie("token"); return r

@app.get("/api/v1/auth/me")
def me(u: User = Depends(current_user)):
    return ok({"id": u.id, "email": u.email, "role": u.role})

@app.post("/api/v1/auth/change-password")
def change_pw(b: PwIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    if not bcrypt.checkpw(b.old_password.encode(), u.password_hash.encode()):
        raise HTTPException(400, "Old password incorrect")
    u.password_hash = bcrypt.hashpw(b.new_password.encode(), bcrypt.gensalt()).decode()
    db.commit(); return ok(None, "Password changed")

# ---------- records ----------
@app.post("/api/v1/records")
def create_rec(b: RecordIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    r = Record(user_id=u.id, name=b.name, price=b.price, billing_cycle=b.billing_cycle,
               renewal_date=b.renewal_date, status=b.status,
               phone_enc=fernet.encrypt(b.phone.encode()).decode())
    db.add(r); db.commit(); db.refresh(r)
    return ok(rec_out(r), "Created", 201)

@app.get("/api/v1/records")
def list_rec(u: User = Depends(current_user), db: Session = Depends(get_db)):
    return ok([rec_out(r) for r in db.query(Record).filter_by(user_id=u.id).all()])

def own(db, u, rid):
    r = db.get(Record, rid)
    if not r or r.user_id != u.id: raise HTTPException(404, "Record not found")
    return r

@app.get("/api/v1/records/{rid}")
def get_rec(rid: int, u: User = Depends(current_user), db: Session = Depends(get_db)):
    return ok(rec_out(own(db, u, rid)))

@app.put("/api/v1/records/{rid}")
def upd_rec(rid: int, b: RecordIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    r = own(db, u, rid)
    r.name, r.price, r.billing_cycle, r.renewal_date, r.status = b.name, b.price, b.billing_cycle, b.renewal_date, b.status
    r.phone_enc = fernet.encrypt(b.phone.encode()).decode()
    db.commit(); return ok(rec_out(r), "Updated")

@app.delete("/api/v1/records/{rid}")
def del_rec(rid: int, u: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(own(db, u, rid)); db.commit(); return ok(None, "Deleted")

@app.get("/api/v1/admin/users")
def admin_users(a: User = Depends(require_admin), db: Session = Depends(get_db)):
    return ok([{"id": x.id, "email": x.email, "role": x.role} for x in db.query(User).all()])

# ---------- health / whoami ----------
@app.get("/api/v1/health")
def health():
    try:
        with engine.connect() as c: c.execute(text("SELECT 1"))
        dbok = True
    except Exception:
        dbok = False
    return ok({"hostname": socket.gethostname(), "ip": SERVER_IP, "database": dbok})

@app.get("/api/v1/whoami")
def whoami(request: Request):
    cip = request.client.host
    local = cip in ("127.0.0.1", "::1", SERVER_IP)
    return ok({"client_ip": cip, "server_ip": SERVER_IP, "type": "local" if local else "remote"})