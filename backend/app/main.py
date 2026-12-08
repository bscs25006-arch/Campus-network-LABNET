import asyncio
from contextlib import asynccontextmanager
from .netinfo import client_info
import jwt
from .netinfo import client_info
from .security import decode_token

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException
import time
from starlette.middleware.base import BaseHTTPMiddleware
from .database import SessionLocal
from .models import AccessLog

from . import models  # noqa: F401  (registers the tables)
from .database import Base, engine
from .responses import fail
from .config import CHECK_EVERY_S
from .routers import system, auth, admin, labs, heartbeat
from .services import housekeeping_once


# ---------- background task (Aisha, task B4) ----------
async def housekeeping_loop():
    """Every CHECK_EVERY_S seconds: expire old bookings and delete old heartbeats."""
    while True:
        try:
            await run_in_threadpool(housekeeping_once)
        except Exception as e:
            print("housekeeping failed:", e)
        await asyncio.sleep(CHECK_EVERY_S)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:  # app still starts, /health will show database: false
        print("Could not create tables (is PostgreSQL running?):", e)
    task = asyncio.create_task(housekeeping_loop())   # start the background task
    yield
    task.cancel()                                     # stop it when the server stops


app = FastAPI(title="LabNet: Campus Lab Subnets and PC Availability", lifespan=lifespan)

class ConnectionLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/api/v1/heartbeat":
            return await call_next(request)

        start_time = time.time()

        client_ip, client_port, origin = client_info(request)

        response = await call_next(request)

        response_ms = int((time.time() - start_time) * 1000)

        user_id = None
        token = request.cookies.get("token")

        if token:
            try:
                claims = decode_token(token)
                user_id = int(claims["sub"])
            except (jwt.PyJWTError, ValueError, TypeError, KeyError):
                user_id = None

        db = SessionLocal()
        try:
            log = AccessLog(
                client_ip=client_ip,
                client_port=client_port,
                origin=origin,
                method=request.method,
                endpoint=request.url.path,
                status_code=response.status_code,
                response_ms=response_ms,
                user_id=user_id
            )
            db.add(log)
            db.commit()
        except Exception as e:
            db.rollback()
            print("Connection log error:", e)
        finally:
            db.close()

        return response


app.add_middleware(ConnectionLogMiddleware)

app.include_router(system.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(labs.router)
app.include_router(heartbeat.router)


# ---------- consistent JSON errors ----------
@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    return fail(str(exc.detail), exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # FastAPI returns 422 by default. The project wants 400.
    details = [{"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"]}
               for e in exc.errors()]
    return fail("Invalid input", 400, details)


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception):
    return fail("Internal server error", 500)