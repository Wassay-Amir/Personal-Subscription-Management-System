"""FastAPI app. Run from the project root:
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from backend.database import init_db
from backend.responses import fail
from backend.routes import admin, auth, records, system

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
log = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()  # creates missing tables
    except Exception as exc:  # keep the API up so /health can report database: false
        log.error("Could not prepare the database: %s", exc)
    yield


# Docs live under /api so they also work through Nginx on VM1 (only /api/ is proxied).
app = FastAPI(
    title="Personal Subscription Management API",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)

for module in (auth, records, admin, system):
    app.include_router(module.router, prefix="/api/v1")


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc: RequestValidationError):
    # FastAPI's default is 422; the project wants 400.
    problems = []
    for e in exc.errors():
        field = ".".join(str(p) for p in e["loc"] if p != "body")
        problems.append(f"{field}: {e['msg']}" if field else e["msg"])
    return fail("Invalid input", 400, problems)


@app.exception_handler(HTTPException)
async def http_error(request, exc: HTTPException):
    return fail(str(exc.detail), exc.status_code)


@app.exception_handler(Exception)
async def server_error(request, exc: Exception):
    log.exception("Unhandled error on %s %s", request.method, request.url.path)
    return fail("Internal server error", 500)
