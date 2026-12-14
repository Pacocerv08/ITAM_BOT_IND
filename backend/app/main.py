"""Punto de entrada de la API del ITAM Bot."""

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()  # en local lee el .env; en Render las variables vienen del dashboard

app = FastAPI(
    title="ITAM Bot — Cafetería",
    description="API para pedir comida en la cafetería del ITAM con un agente de IA.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    # Solo la app de Lovable (publicada y previews) y localhost pueden llamar a la API
    allow_origins=["https://cafecito-order-flow.lovable.app"],
    allow_origin_regex=r"https://.*\.(lovable\.app|lovableproject\.com)|http://localhost(:\d+)?",
    allow_methods=["GET", "POST"],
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

from app.routers import menu  # noqa: E402
app.include_router(menu.router)

from app.routers import pedidos  # noqa: E402
app.include_router(pedidos.router)
