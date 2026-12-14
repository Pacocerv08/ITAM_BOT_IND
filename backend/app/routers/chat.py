"""Endpoint del chat con el agente. Dueño: @Pacocerv08 (PR: feat/chat-endpoint)."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.services import agente

router = APIRouter(prefix="/chat", tags=["chat"])


class Mensaje(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    mensajes: list[Mensaje]


@router.post("")
def chat(req: ChatRequest) -> dict:
    """Recibe el historial del chat y regresa {"respuesta": str, "pedido": dict | None}."""
    return agente.responder([m.model_dump() for m in req.mensajes])
