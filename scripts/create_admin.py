"""Make a user an admin. Creates the user first if it does not exist.

    python -m scripts.create_admin admin@example.com

The password is asked for safely (not typed on the command line).
"""
import getpass
import sys

from backend.database import SessionLocal, init_db
from backend.models import User
from backend.security import hash_password


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.create_admin <email>")
    email = sys.argv[1].strip().lower()

    init_db()
    with SessionLocal() as db:
        user = db.query(User).filter_by(email=email).first()
        if user is None:
            password = getpass.getpass(f"New password for {email} (8+ characters): ")
            if len(password) < 8 or len(password.encode()) > 72:
                sys.exit("Password must be 8 to 72 characters.")
            user = User(email=email, password_hash=hash_password(password))
            db.add(user)
        user.role = "admin"
        db.commit()
    print(f"{email} is now an admin.")


if __name__ == "__main__":
    main()
