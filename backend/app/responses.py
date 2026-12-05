from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def ok(data=None, status=200):
    return JSONResponse(
        status_code=status,
        content=jsonable_encoder({"success": True, "data": data, "error": None}),
    )


def fail(message, status, details=None):
    return JSONResponse(
        status_code=status,
        content=jsonable_encoder(
            {"success": False, "data": None, "error": {"message": message, "details": details}}
        ),
    )