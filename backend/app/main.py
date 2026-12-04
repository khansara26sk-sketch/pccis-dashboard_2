
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routes import api_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Create required upload directories.
    # Database tables are managed by Alembic migrations.
    settings = get_settings()

    for directory in (
        settings.upload_dir,
        settings.originals_dir,
        settings.processed_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="PCCIS API",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Existing configured origins
    configured_origins = {
        origin.rstrip("/")
        for origin in settings.cors_origins
        if origin
    }

    # Production frontend URL
    configured_origins.add(
        "https://pccis-dashboard-2-1.onrender.com"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=sorted(configured_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Total-Count"],
    )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request,
        exc: RequestValidationError,
    ):
        # Avoid returning submitted values such as passwords.
        errors = [
            {
                "loc": error["loc"],
                "msg": error["msg"],
                "type": error["type"],
            }
            for error in exc.errors()
        ]

        return JSONResponse(
            status_code=422,
            content={
                "detail": jsonable_encoder(errors)
            },
        )

    # Register API routes
    app.include_router(api_router)

    @app.get("/", tags=["system"])
    def root():
        return {
            "service": "PCCIS API",
            "status": "ok",
            "health": "/api/health",
            "docs": "/docs",
        }

    return app


app = create_app()
