from fastapi import APIRouter, Depends, HTTPException

from app.core.deps import get_current_user
from app.core.config import settings
from app.models.user import User
from app.services.ollama_client import ollama

router = APIRouter(prefix="/models", tags=["models"])


@router.get("")
async def list_models(_: User = Depends(get_current_user)) -> dict:
    try:
        raw = await ollama.list_models()
    except Exception as e:
        raise HTTPException(502, f"连接 Ollama 失败: {e}")
    items = [
        {
            "name": m.get("name"),
            "size": m.get("size"),
            "modified_at": m.get("modified_at"),
            "family": (m.get("details") or {}).get("family"),
            "parameter_size": (m.get("details") or {}).get("parameter_size"),
        }
        for m in raw
    ]
    return {
        "items": items,
        "default_chat": settings.default_chat_model,
        "embed": settings.embed_model,
    }
