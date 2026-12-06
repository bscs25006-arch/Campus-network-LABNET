from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import models  # noqa: F401  (registers the tables)
from .database import Base, engine
from .responses import fail
from .routers import system, auth, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:  # app still starts, /health will show database: false
        print("Could not create tables (is PostgreSQL running?):", e)
    yield


app = FastAPI(title="LabNet: Campus Lab Subnets and PC Availability", lifespan=lifespan)

app.include_router(system.router)
app.include_router(auth.router)
app.include_router(admin.router)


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