from fastapi import APIRouter

from app.api.v1 import auth, users, models, conversations, chat, kb, documents, chunks, qa

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(models.router)
api_router.include_router(conversations.router)
api_router.include_router(chat.router)
api_router.include_router(kb.router)
api_router.include_router(documents.router)
api_router.include_router(chunks.router)
api_router.include_router(qa.router)
