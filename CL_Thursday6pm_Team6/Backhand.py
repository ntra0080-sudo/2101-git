"""
Login System Backend

- MySQL database via SQLAlchemy
- Student sign up (email unique, password hashed)
- Login with email+password 
- /home and /me require login
- Logout clears session and timestamps logout
- Admin can create instructor accounts 


"""

import os, uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel, EmailStr, constr

from sqlalchemy import (
    create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey, select, Index
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session as DBSession
from passlib.hash import bcrypt

# Configuration

DB_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@127.0.0.1:3306/lms_auth")

# Secret used by SessionMiddleware to sign session cookies
SESSION_SECRET = os.getenv("SESSION_SECRET", "CHANGE_ME")

# Database setup
engine = create_engine(DB_URL, future=True, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()

# UTC timestamp helper
utcnow = lambda: datetime.now(timezone.utc)


#Database tables

class Role(Base):
    """
    Different types of roles:
      - admin
      - instructor
      - student
    """
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String(32), unique=True, nullable=False)


class User(Base):
    """
    Core user record.
    Password not stored as plain texts but hashes(bcrypt)
    """
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class LoginEvent(Base):
    """
    Keeps a record of logins & logouts of users
   
    """
    __tablename__ = "login_events"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(64), index=True, nullable=False)
    login_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    logout_at = Column(DateTime(timezone=True), nullable=True)
    ip = Column(String(64))
    user_agent = Column(String(512))

# Useful composite index for reporting
Index("ix_login_user_time", LoginEvent.user_id, LoginEvent.login_at)

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

# Seed required roles once
with SessionLocal() as db:
    for r in ("admin", "instructor", "student"):
        if not db.execute(select(Role).where(Role.name == r)).scalar_one_or_none():
            db.add(Role(name=r))
    db.commit()


# FastAPI app 

app = FastAPI(title="LMS Backend (Simple)")


app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

#Login System with cookies
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site="lax")

# In-memory session map (sid -> user_id). Simple for class sprint.
SESSIONS: dict[str, int] = {}


# Helpers & dependencies

def get_db():
    """Yields a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_role_id(db: DBSession, name: str) -> int:
    """Find role id by name (admin,instructor,student)."""
    return db.execute(select(Role.id).where(Role.name == name)).scalar_one()


def current_user(req: Request, db: DBSession) -> User:
    """
    Reads session cookie, maps to user_id, and returns the User.
    Raises 401 if not logged in or inactive.
    """
    sid: Optional[str] = req.session.get("sid")
    if not sid or sid not in SESSIONS:
        raise HTTPException(401, "Not logged in")
    uid = SESSIONS[sid]
    user = db.execute(select(User).where(User.id == uid, User.is_active == True)).scalar_one_or_none()
    if not user:
        raise HTTPException(401, "User not found or inactive")
    return user



#User Info and Form Validation 

Password = constr(min_length=8, max_length=128)
Name = constr(strip_whitespace=True, min_length=1, max_length=120)

class SignUpIn(BaseModel):
    """Student sign up payload."""
    name: Name
    email: EmailStr
    password: Password

class LoginIn(BaseModel):
    """Login payload."""
    email: EmailStr
    password: Password

class MeOut(BaseModel):
    """ user info for UI."""
    id: int
    username: str
    email: EmailStr
    role: str

class CreateInstructorIn(BaseModel):
    """For Admin-only - create instructor accounts."""
    name: Name
    email: EmailStr
    temp_password: Password

# Routes

@app.get("/health")
def health():
    """To confirm the backhand is running."""
    return {"ok": True}


@app.post("/auth/student/signup", status_code=201)
def signup(data: SignUpIn, db: DBSession = Depends(get_db)):
    """
    Create a student account.
    - Instructors cannot sign up publicly (admin creates them).
    - Ensures emails are unquire 
    - Stores passwords as bcrypt hash 
    """
    if db.execute(select(User).where(User.email == data.email)).scalar_one_or_none():
        raise HTTPException(409, "Email already exists")
    user = User(
        username=data.name,
        email=data.email,
        password_hash=bcrypt.hash(data.password),
        role_id=get_role_id(db, "student"),
    )
    db.add(user)
    db.commit()
    return {"ok": True, "message": "Student created"}


@app.post("/auth/login")
def login(data: LoginIn, req: Request, db: DBSession = Depends(get_db)):
    """
    Login with email + password.
    - If successful: create a server session, set cookie and insert LoginEvent.
    - If failed: 401 error 
    """
    user = db.execute(select(User).where(User.email == data.email, User.is_active == True)).scalar_one_or_none()
    if not user or not bcrypt.verify(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")

    sid = uuid.uuid4().hex
    req.session["sid"] = sid            # signed cookie → browser/client
    SESSIONS[sid] = user.id             # server-side map sid → user_id

    db.add(LoginEvent(user_id=user.id, session_id=sid, user_agent=req.headers.get("user-agent")))
    db.commit()
    return {"ok": True, "message": "Logged in"}


@app.post("/auth/logout")
def logout(req: Request, db: DBSession = Depends(get_db)):
    """
    Logout current session.
    - Clears cookie and memory session map.
    - Stamps logout timestamp for this session in LoginEvent.
    """
    sid = req.session.get("sid")
    if sid and sid in SESSIONS:
        db_event = db.execute(
            select(LoginEvent).where(LoginEvent.session_id == sid, LoginEvent.logout_at == None)
        ).scalar_one_or_none()
        if db_event:
            db_event.logout_at = utcnow()
        db.commit()
        SESSIONS.pop(sid, None)
        req.session.clear()
    return {"ok": True, "message": "Logged out"}


@app.get("/me", response_model=MeOut)
def me(req: Request, db: DBSession = Depends(get_db)):
    """
    - Used by the GUI to know who is logged in and their role.
    """
    user = current_user(req, db)
    rname = db.execute(select(Role.name).where(Role.id == user.role_id)).scalar_one()
    return MeOut(id=user.id, username=user.username, email=user.email, role=rname)


@app.get("/home")
def home(req: Request, db: DBSession = Depends(get_db)):
    """
    Homepage
    - Requires login to access.
    
    """
    user = current_user(req, db)
    rname = db.execute(select(Role.name).where(Role.id == user.role_id)).scalar_one()
    options = {
        "student":    ["View enrolled courses", "Check progress"],
        "instructor": ["Create/edit lessons", "View classrooms"],
        "admin":      ["Create instructors", "Manage courses"],
    }[rname]
    return {"greeting": f"Welcome, {user.username}", "role": rname, "next_steps": options}


@app.post("/admin/instructors", status_code=201)
def create_instructor(data: CreateInstructorIn, req: Request, db: DBSession = Depends(get_db)):
    """
    Admins only can create instructor accounts.
    - Instructors cannot sign up publicly.
    - Validates unique email.
    """
    caller = current_user(req, db)
    caller_role = db.execute(select(Role.name).where(Role.id == caller.role_id)).scalar_one()
    if caller_role != "admin":
        raise HTTPException(403, "Forbidden")

    if db.execute(select(User).where(User.email == data.email)).scalar_one_or_none():
        raise HTTPException(409, "Email already exists")

    inst = User(
        username=data.name,
        email=data.email,
        password_hash=bcrypt.hash(data.temp_password),
        role_id=get_role_id(db, "instructor"),
    )
    db.add(inst)
    db.commit()
    return {"ok": True, "id": inst.id}