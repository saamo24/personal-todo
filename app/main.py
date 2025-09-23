import logging
from contextlib import asynccontextmanager

import subprocess
import sys

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.db import async_engine

from app.models.user import User
from app.models.todo import Todo

from app.routes.auth import router as auth_router
from app.routes.todo import router as todos_router

logger = logging.getLogger(__name__)


def run_alembic_migrations():
    """Run Alembic migrations to ensure database is up to date."""

    try:
        logger.info("Running Alembic migrations...")
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            check=True,
        )
        logger.info("Alembic migrations completed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Alembic migration failed: {e}")
        raise e


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown logic."""

    # Startup
    try:
        # Run Alembic migrations (optional, for production)
        run_alembic_migrations()
        # Create tables if needed (for dev)
        async with async_engine.begin() as conn:
            await conn.run_sync(User.metadata.create_all)
            await conn.run_sync(Todo.metadata.create_all)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.warning(f"Database initialization failed: {e}")

    # Redis initialization placeholder
    try:
        # redis_manager = await get_redis_manager()
        # await redis_manager.ping()
        logger.info("Redis would initialize here (placeholder)")
    except Exception as e:
        logger.warning(f"Redis initialization failed: {e}")

    yield

    # Shutdown
    try:
        # await close_redis_connection()
        logger.info("Redis would close here (placeholder)")
    except Exception as e:
        logger.warning(f"Redis shutdown failed: {e}")


# ----------------------
# App creation
# ----------------------
app = FastAPI(
    title="Personal Todo API",
    description="API for managing users and todos",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }

    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            if method in ["get", "post", "put", "delete"]:
                # Skip auth endpoints
                if not path.startswith("/api/v1/auth"):
                    openapi_schema["paths"][path][method]["security"] = [
                        {"BearerAuth": []}
                    ]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(todos_router, prefix="/api/v1")


# ----------------------
# Endpoints
# ----------------------
@app.get("/")
async def root():
    return {"status": "ok", "message": "Personal Todo API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "personal-todo-api"}


# ----------------------
# Global exception handlers
# ----------------------
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )
