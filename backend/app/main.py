import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

# Bypass VPN system proxy for all local services (Qdrant, Redis, MySQL, Ollama)
_LOCAL = "localhost,127.0.0.1,::1"
for _k in ("NO_PROXY", "no_proxy"):
    _existing = os.environ.get(_k, "")
    if _LOCAL not in _existing:
        os.environ[_k] = f"{_LOCAL},{_existing}".strip(",")
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.env.lower() not in {"dev", "local", "test"} and settings.jwt_secret in {
        "change-me",
        "change-me-to-a-long-random-string",
    }:
        raise RuntimeError("JWT_SECRET must be changed outside development")

    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

    # Warm models so the first chat doesn't pay cold-load latency. Keep a
    # strong ref on app.state so tasks aren't garbage-collected mid-flight.
    import asyncio

    app.state.warm_tasks = []
    if settings.warm_models_on_start:
        from app.services.ollama_client import ollama

        async def _warm():
            try:
                await ollama.warm(settings.default_chat_model)
                await ollama.warm(settings.embed_model)
            except Exception:
                pass

        app.state.warm_tasks.append(asyncio.create_task(_warm()))

    if settings.warm_reranker_on_start:
        def _warm_reranker():
            try:
                from app.services.rag.reranker import rerank_scores
                rerank_scores("warmup", ["warmup"])
            except Exception:
                pass

        asyncio.get_running_loop().run_in_executor(None, _warm_reranker)

    try:
        yield
    finally:
        try:
            from app.services.ollama_client import ollama
            await ollama.aclose()
        except Exception:
            pass
        try:
            from app.services.vector_store import close_client
            close_client()
        except Exception:
            pass


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "app": settings.app_name, "env": settings.env}
