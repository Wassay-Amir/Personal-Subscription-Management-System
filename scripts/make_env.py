"""Create the .env file with fresh secrets, and create the database if it is missing.

    python -m scripts.make_env

Asks for your PostgreSQL details (press Enter to accept the default in brackets).
Every machine gets its own JWT_SECRET and FERNET_KEY; they never go into Git.
"""
import getpass
import re
import secrets
import sys
from pathlib import Path
from urllib.parse import quote

from cryptography.fernet import Fernet
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def ask(question: str, default: str) -> str:
    return input(f"{question} [{default}]: ").strip() or default


def create_database_if_missing(url: str) -> None:
    db_name = make_url(url).database
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", db_name or ""):
        print(f"Skipping database creation: unusual name {db_name!r}")
        return
    admin_url = make_url(url).set(database="postgres")
    try:
        engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", connect_args={"connect_timeout": 5})
        with engine.connect() as conn:
            exists = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": db_name}).scalar()
            if exists:
                print(f"Database '{db_name}' already exists.")
            else:
                conn.execute(text(f'CREATE DATABASE "{db_name}"'))
                print(f"Created database '{db_name}'.")
    except Exception as exc:
        print(f"\nCould not connect to PostgreSQL to create '{db_name}': {exc.__class__.__name__}: {exc}")
        print("Check that PostgreSQL is running and the password is right, then edit .env or run this again with --force.")


def main() -> None:
    if ENV_FILE.exists() and "--force" not in sys.argv:
        print(f"{ENV_FILE} already exists. Run with --force to replace it "
              "(new keys make old encrypted phone numbers unreadable).")
        return

    print("PostgreSQL connection (press Enter to keep the default):")
    user = ask("  user", "postgres")
    password = getpass.getpass("  password: ")
    host = ask("  host", "127.0.0.1")
    port = ask("  port", "5432")
    database = ask("  database name", "subscription_db")
    server_ip = ask("IP this machine is reached on (SERVER_IP; VM2 = 192.168.26.20)", "127.0.0.1")

    url = f"postgresql+psycopg2://{quote(user, safe='')}:{quote(password, safe='')}@{host}:{port}/{database}"
    ENV_FILE.write_text(
        "# Created by scripts/make_env.py. Never commit this file.\n"
        f"DATABASE_URL={url}\n"
        f"JWT_SECRET={secrets.token_urlsafe(48)}\n"
        f"FERNET_KEY={Fernet.generate_key().decode()}\n"
        "JWT_EXPIRE_MINUTES=30\n"
        f"SERVER_IP={server_ip}\n"
        "COOKIE_SECURE=false\n",
        encoding="utf-8",
    )
    print(f"\nWrote {ENV_FILE}")
    create_database_if_missing(url)
    print("\nNext: uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload")


if __name__ == "__main__":
    main()
