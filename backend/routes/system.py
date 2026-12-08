import logging
import socket

from fastapi import APIRouter, Request

from backend.config import SERVER_IP
from backend.database import database_is_up
from backend.responses import ok

router = APIRouter(tags=["system"])
log = logging.getLogger("app")


@router.get("/health")
def health():
    return ok({"hostname": socket.gethostname(), "ip": SERVER_IP, "database": database_is_up()})


@router.get("/whoami")
def whoami(request: Request):
    # client_ip is the machine that opened the TCP connection to the backend.
    # Behind Nginx that is VM1; the real browser IP arrives in the X-Real-IP header.
    client_ip = request.client.host if request.client else None
    real_ip = request.headers.get("x-real-ip")
    forwarded_for = request.headers.get("x-forwarded-for")
    kind = "local" if client_ip in ("127.0.0.1", "::1", SERVER_IP) else "remote"
    log.info("whoami: client=%s X-Real-IP=%s X-Forwarded-For=%s", client_ip, real_ip, forwarded_for)
    return ok({
        "client_ip": client_ip,
        "server_ip": SERVER_IP,
        "type": kind,
        "x_real_ip": real_ip,
        "x_forwarded_for": forwarded_for,
    })
