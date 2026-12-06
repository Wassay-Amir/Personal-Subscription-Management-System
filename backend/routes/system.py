
import socket
from fastapi import Request
from backend.schemas.system import ValidationDemo

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.config import SERVER_IP


router = APIRouter()


@router.get("/health")
def health_check(db: Session = Depends(get_db)):

    database_connected = True

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        database_connected = False

    return {
        "success": database_connected,
        "message": "Health check completed",
        "data": {
            "hostname": socket.gethostname(),
            "ip": SERVER_IP,
            "database": database_connected
        }
    }



@router.get("/whoami")
def who_am_i(request: Request):

    client_ip = request.client.host

    connection_type = (
        "LOCAL"
        if client_ip in ["127.0.0.1", SERVER_IP]
        else "REMOTE"
    )

    return {
        "success": True,
        "message": "Client information retrieved successfully",
        "data": {
            "client_ip": client_ip,
            "server_ip": SERVER_IP,
            "connection": connection_type
        }
    }


@router.post("/validation-test")
def validation_test(data: ValidationDemo):
    return {
        "success": True,
        "message": "Input validation successful",
        "data": {
            "name": data.name,
            "age": data.age
        }
    }