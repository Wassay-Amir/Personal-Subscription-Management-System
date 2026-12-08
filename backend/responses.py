from fastapi.responses import JSONResponse


def ok(data=None, message: str = "OK", status_code: int = 200) -> JSONResponse:
    """Every response has the same shape: {"success", "message", "data"}."""
    return JSONResponse({"success": True, "message": message, "data": data}, status_code=status_code)


def fail(message: str, status_code: int, data=None) -> JSONResponse:
    return JSONResponse({"success": False, "message": message, "data": data}, status_code=status_code)
