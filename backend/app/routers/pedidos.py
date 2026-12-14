"""Endpoints de pedidos. Dueño: @javiescal21 (PR: feat/pedidos-api)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import pedidos

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


class ItemPedido(BaseModel):
    platillo_id: str
    cantidad: int  # la validación (>= 1) la hace el servicio para responder 400


class NuevoPedido(BaseModel):
    nombre_cliente: str
    items: list[ItemPedido]


@router.post("", status_code=201)
def crear(pedido: NuevoPedido) -> dict:
    """Crea un pedido en estado pendiente. Aparece en la vista Cocina de la app."""
    try:
        return pedidos.crear_pedido(
            [item.model_dump() for item in pedido.items], pedido.nombre_cliente
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{pedido_id}")
def obtener(pedido_id: str) -> dict:
    """Regresa el pedido con su estado, o 404 si no existe."""
    pedido = pedidos.obtener_pedido(pedido_id)
    if pedido is None:
        raise HTTPException(status_code=404, detail=f"No existe el pedido {pedido_id}")
    return pedido
