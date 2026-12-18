import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.chats.router import router as chats_router
from backend.core.config import CORS_ORIGINS, MODELS_CONFIG
from backend.core.errors import register_error_handlers
from backend.core.logging import setup_logging
from backend.llm.gateway import LLMGateway
from backend.llm.registry import ModelRegistry
from backend.llm.router import router as llm_router

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    registry = ModelRegistry.from_yaml(MODELS_CONFIG)
    app.state.registry = registry
    app.state.gateway = LLMGateway(registry)
    logger.info(f"Loaded {len(registry.all())} models from {MODELS_CONFIG}")
    yield
    await app.state.gateway.close()


app = FastAPI(title="Dagon AI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(llm_router, prefix="/api")
app.include_router(chats_router, prefix="/api")
