
import bcrypt
from collections import defaultdict
from datetime import datetime, timezone
from time import time

from sqlalchemy import (
    Table,
    Column,
    Integer,
    String,
    Boolean,
    MetaData,
    text
)
from sqlalchemy.exc import IntegrityError

from src.database import engine


# -------------------------------
# DATABASE TABLE
# -------------------------------

metadata = MetaData()

app_users = Table(
    "app_users",
    metadata,
    Column("user_id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(100), unique=True, nullable=False),
    Column("password_hash", String(255), nullable=False),
    Column("role", String(30), nullable=False),
    Column("is_active", Boolean, nullable=False, default=True),
    Column("created_at", String(50), nullable=False)
)


# -------------------------------
# ALLOWED EMPLOYEE ROLES
# -------------------------------

ALLOWED_ROLES = [
    "Support Staff",
    "Analyst",
    "Auditor",
    "Admin"
]


# -------------------------------
# LOGIN ATTEMPT PROTECTION
# -------------------------------

LOGIN_ATTEMPTS = defaultdict(list)

MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 300


# -------------------------------
# CREATE AUTHENTICATION TABLE
# -------------------------------

def create_auth_table():
    metadata.create_all(engine, tables=[app_users])


# -------------------------------
# CREATE EMPLOYEE ACCOUNT
# -------------------------------

def create_user(username, password, role):

    username = username.strip()

    if not username or not password:
        raise ValueError("Username and password are required")

    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid employee role")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters")

    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password must not exceed 72 bytes")

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    query = app_users.insert().values(
        username=username,
        password_hash=password_hash,
        role=role,
        is_active=True,
        created_at=datetime.now(timezone.utc).isoformat()
    )

    try:
        with engine.begin() as conn:
            conn.execute(query)

        return True

    except IntegrityError:
        raise ValueError("Username already exists")


# -------------------------------
# AUTHENTICATE EMPLOYEE
# -------------------------------

def authenticate_user(username, password):

    username = username.strip().lower()
    now = time()

    attempts = LOGIN_ATTEMPTS[username]

    # Remove attempts older than 5 minutes
    LOGIN_ATTEMPTS[username] = [
        attempt
        for attempt in attempts
        if now - attempt < LOCKOUT_SECONDS
    ]

    # Check temporary lockout
    if len(LOGIN_ATTEMPTS[username]) >= MAX_ATTEMPTS:
        return None

    query = text("""
        SELECT
            user_id,
            username,
            password_hash,
            role,
            is_active
        FROM app_users
        WHERE LOWER(username) = :username
    """)

    with engine.connect() as conn:
        user = conn.execute(
            query,
            {"username": username}
        ).mappings().first()

    # Reject unknown or inactive accounts
    if not user or not user["is_active"]:
        LOGIN_ATTEMPTS[username].append(now)
        return None

    # Verify password using bcrypt
    password_matches = bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"].encode("utf-8")
    )

    if not password_matches:
        LOGIN_ATTEMPTS[username].append(now)
        return None

    # Reset attempts after successful login
    LOGIN_ATTEMPTS.pop(username, None)

    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "role": user["role"]
    }
