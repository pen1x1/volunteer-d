from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.application.common.exceptions import ApplicationError
from app.core import settings
from app.core.logging import configure_logging
from app.persist import engine
from app.presentation.api.errors import (
    application_error_handler,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.presentation.api.middleware import RequestIdMiddleware
from app.presentation.api.routers.admin import router as admin_router
from app.presentation.api.routers.auth import router as auth_router
from app.presentation.api.routers.billing import router as billing_router
from app.presentation.api.routers.complaints import router as complaints_router
from app.presentation.api.routers.map_objects import router as map_objects_router
from app.presentation.api.routers.organizations import router as organizations_router
from app.presentation.api.routers.tasks import router as tasks_router
from app.presentation.api.routers.ai import router as ai_router
from app.presentation.api.routers.exports import router as exports_router

configure_logging(settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        print(f"DB connection OK: {result.scalar()}")
    yield


app = FastAPI(
    title="Volunteer Platform API",
    description="Backend for the volunteer movement organization platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(RequestIdMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

app.add_exception_handler(ApplicationError, application_error_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)


@app.get("/health", tags=["system"], summary="Healthcheck")
async def healthcheck() -> dict[str, str]:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "down"
    return {"status": "ok", "database": db_status}


app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(map_objects_router)
app.include_router(complaints_router)
app.include_router(tasks_router)
app.include_router(admin_router)
app.include_router(ai_router)
app.include_router(billing_router)
app.include_router(exports_router)
