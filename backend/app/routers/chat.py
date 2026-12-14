"""Endpoint del chat con el agente. Dueño: @Pacocerv08 (PR: feat/chat-endpoint)."""

from typing import Literal

import anthropic
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import agente

router = APIRouter(prefix="/chat", tags=["chat"])

MAX_MENSAJES = 40  # tope de historial para no disparar el costo de tokens


class Mensaje(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    mensajes: list[Mensaje]


@router.post("")
def chat(req: ChatRequest) -> dict:
    """Recibe el historial del chat y regresa {"respuesta": str, "pedido": dict | None}."""
    if not req.mensajes or req.mensajes[-1].role != "user":
        raise HTTPException(400, "El último mensaje tiene que ser del usuario.")
    if len(req.mensajes) > MAX_MENSAJES:
        raise HTTPException(400, "La conversación ya es muy larga, empieza una nueva.")
    if not req.mensajes[-1].content.strip():
        raise HTTPException(400, "El mensaje está vacío.")

    try:
        return agente.responder([m.model_dump() for m in req.mensajes])
    except anthropic.APIError:
        raise HTTPException(502, "El asistente no está disponible, intenta en un momento.")
    except httpx.HTTPError:
        raise HTTPException(502, "No pude conectarme con el menú de la cafetería, intenta en un momento.")
