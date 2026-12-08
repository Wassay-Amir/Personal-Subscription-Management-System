"""App settings. They come from environment variables, normally the .env file
in the project root. Create it with:  python -m scripts.make_env
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

PLACEHOLDERS = ("change-me", "YOUR_DB_PASSWORD")


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value or any(p in value for p in PLACEHOLDERS):
        raise RuntimeError(
            f"{name} is not set. Create the .env file with: python -m scripts.make_env "
            "(see README, 'Quick start')."
        )
    return value


DATABASE_URL = _required("DATABASE_URL")
JWT_SECRET = _required("JWT_SECRET")
FERNET_KEY = _required("FERNET_KEY")

# Address shown by /health and /whoami. Read from .env, never from gethostbyname()
# (on Ubuntu that returns 127.0.1.1). On VM2 this is 192.168.26.20.
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1").strip()

# Must stay false on plain HTTP (Phases 1-2); browsers drop Secure cookies over HTTP.
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").strip().lower() == "true"
COOKIE_NAME = "token"

# The project requires a JWT lifetime between 15 and 30 minutes.
JWT_EXPIRE_MINUTES = min(max(int(os.getenv("JWT_EXPIRE_MINUTES", "30")), 15), 30)
