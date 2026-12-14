"""Punto de entrada de la API del ITAM Bot."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="ITAM Bot — Cafetería",
    description="API para pedir comida en la cafetería del ITAM con un agente de IA.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # prototipo: abrir solo al dominio del front en producción
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    """Healthcheck para CI y monitoreo."""
    return {"status": "ok"}


# Cada integrante monta aquí su router cuando lo tenga listo, p. ej.:
# from app.routers import menu
# app.include_router(menu.router)

from app.routers import chat  # noqa: E402
app.include_router(chat.router)
