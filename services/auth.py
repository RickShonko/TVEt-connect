import hashlib
import os
from datetime import datetime
from db.database import get_conn

def _hash_password(password: str, salt: bytes) -> str:
    # PBKDF2-HMAC (built-in, no extra dependency)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 150_000)
    return dk.hex()

def make_password_hash(password: str) -> str:
    salt = os.urandom(16)
    hashed = _hash_password(password, salt)
    return f"{salt.hex()}${hashed}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, hashed_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        return _hash_password(password, salt) == hashed_hex
    except Exception:
        return False

def create_user(email: str, password: str, role: str) -> int:
    conn = get_conn()
    ph = make_password_hash(password)
    now = datetime.utcnow().isoformat()
    cur = conn.execute(
        "INSERT INTO users(email, password_hash, role, created_at) VALUES(?,?,?,?)",
        (email.lower().strip(), ph, role, now)
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id

def get_user_by_email(email: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),)).fetchone()
    conn.close()
    return row

def ensure_student_profile(user_id: int, full_name: str = "New Student"):
    conn = get_conn()
    existing = conn.execute("SELECT id FROM students WHERE user_id = ?", (user_id,)).fetchone()
    if not existing:
        conn.execute(
            "INSERT INTO students(user_id, full_name, course_id, county, year_of_study, bio) VALUES(?,?,?,?,?,?)",
            (user_id, full_name, None, None, None, "")
        )
        conn.commit()
    conn.close()

def ensure_company_profile(user_id: int, name: str = "New Company"):
    conn = get_conn()
    existing = conn.execute("SELECT id FROM companies WHERE user_id = ?", (user_id,)).fetchone()
    if not existing:
        conn.execute(
            "INSERT INTO companies(user_id, name, sector, location, verified) VALUES(?,?,?,?,?)",
            (user_id, name, "", "", 0)
        )
        conn.commit()
    conn.close()