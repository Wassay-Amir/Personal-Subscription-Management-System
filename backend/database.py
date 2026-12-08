import logging

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.config import DATABASE_URL

log = logging.getLogger("app")

# connect_timeout keeps /health fast when PostgreSQL is down.
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={"connect_timeout": 3})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def database_is_up() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def init_db() -> None:
    """Create missing tables. Safe to run on every start, also with several
    gunicorn workers: the advisory lock lets only one worker do it at a time."""
    import backend.models  # noqa: F401  (registers the tables on Base)

    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(260026)"))
        _upgrade_phase1_tables(conn)
        Base.metadata.create_all(conn)


def _upgrade_phase1_tables(conn) -> None:
    """Phase 1 stored price as a float and renewal_date as text.
    Convert old tables in place so nobody has to drop their data."""
    insp = inspect(conn)
    if "records" not in insp.get_table_names():
        return
    types = {c["name"]: str(c["type"]).upper() for c in insp.get_columns("records")}
    if "VARCHAR" in types.get("renewal_date", ""):
        log.info("Upgrading records.renewal_date to DATE")
        conn.execute(text("ALTER TABLE records ALTER COLUMN renewal_date TYPE DATE USING renewal_date::date"))
    if any(t in types.get("price", "") for t in ("FLOAT", "DOUBLE", "REAL")):
        log.info("Upgrading records.price to NUMERIC(10, 2)")
        conn.execute(text("ALTER TABLE records ALTER COLUMN price TYPE NUMERIC(10, 2)"))
