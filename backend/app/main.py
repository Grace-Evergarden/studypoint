from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app.db import database_engine
from app.exceptions import SafeServerErrors, errors, register_error_handlers
from app.routers import auth, courses, health, study
from app.services.study import StudyGeneration
from app.uploads import UploadLimit



def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    engine = database_engine(settings)
    health_engine = database_engine(settings, dedicated=True)
    study_generation = StudyGeneration(engine, health_engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            study_generation.close()
            health_engine.dispose()
            engine.dispose()

    app = FastAPI(title="StudyPoint API", version="1.0.0", lifespan=lifespan, responses=errors(500))
    app.state.settings = settings
    app.state.engine = engine
    app.state.health_engine = health_engine
    app.state.study_generation = study_generation
    app.add_middleware(UploadLimit, max_pdf_size=settings.max_pdf_size_bytes)
    app.add_middleware(SafeServerErrors)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    register_error_handlers(app)
    app.include_router(health.router, prefix="/api/v1", tags=["health"])
    app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
    app.include_router(courses.router, prefix="/api/v1", tags=["courses"])
    app.include_router(study.router, prefix="/api/v1", tags=["study"])
    return app
