"""Print what is really stored in PostgreSQL (for the evidence report):
bcrypt password hashes and Fernet-encrypted phone numbers.

    python -m scripts.show_db
"""
from sqlalchemy import text

from backend.database import engine

with engine.connect() as conn:
    print("users (email, password_hash):")
    for row in conn.execute(text("SELECT email, password_hash FROM users ORDER BY id")):
        print("  ", tuple(row))
    print("records (id, name, phone_enc):")
    for row in conn.execute(text("SELECT id, name, phone_enc FROM records ORDER BY id")):
        print("  ", tuple(row))
