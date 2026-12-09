from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.database import engine
from app.config.schema import prepare_database_schema
from app.config.settings import FRONTEND_ORIGIN
from app.controller.auth_controller import router as auth_router
from app.controller.candidate_profile_controller import router as candidate_profile_router
from app.controller.interview_controller import router as interview_router
from app.exception.exception_handlers import register_exception_handlers


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    prepare_database_schema(engine)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="IntelliHire API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FRONTEND_ORIGIN],
        allow_headers=["Authorization", "Content-Type"],
        allow_methods=["*"],
    )
    app.include_router(auth_router)
    app.include_router(candidate_profile_router)
    app.include_router(interview_router)
    register_exception_handlers(app)
    return app


app = create_app()
