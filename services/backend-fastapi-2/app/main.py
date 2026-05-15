from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.application.common.exceptions import ApplicationError
from app.core import settings
from app.core.logging import configure_logging
from app.persist import engine
from app.presentation.api.errors import application_error_handler, http_exception_handler, unhandled_exception_handler, validation_exception_handler
from app.presentation.api.middleware import RequestIdMiddleware
from app.presentation.api.routers.admin import router as admin_router
from app.presentation.api.routers.ai import router as ai_router
from app.presentation.api.routers.auth import router as auth_router
from app.presentation.api.routers.complaints import router as complaints_router
from app.presentation.api.routers.map_objects import router as map_objects_router
from app.presentation.api.routers.organizations import router as organizations_router
from app.presentation.api.routers.tasks import router as tasks_router
configure_logging(settings.LOG_LEVEL)
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    yield
app = FastAPI(title="Volunteer Platform API", version="1.0.0", lifespan=lifespan)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_exception_handler(ApplicationError, application_error_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)
@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok", "database": "ok"}
app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(map_objects_router)
app.include_router(complaints_router)
app.include_router(tasks_router)
app.include_router(admin_router)
app.include_router(ai_router)
