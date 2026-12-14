"""Servicio de pedidos. Dueño: @javiescal21 (PR: feat/pedidos-api).

Contrato: no cambies las firmas sin avisar, porque el agente y las pruebas las usan.
Para el prototipo los pedidos se guardan en memoria (un dict).
"""

ESTADOS = ("confirmado", "en_preparacion", "listo", "entregado")


def calcular_total(items: list[dict]) -> float:
    """Suma precio x cantidad.

    `items` es una lista de {"platillo_id": str, "cantidad": int}.
    Lanza ValueError si un platillo no existe, no está disponible o la cantidad es < 1.
    """
    raise NotImplementedError


def crear_pedido(items: list[dict], nombre_cliente: str) -> dict:
    """Crea un pedido en estado "confirmado".

    Regresa {"id": str, "nombre_cliente": str, "items": [...], "total": float, "estado": str}.
    """
    raise NotImplementedError


def obtener_pedido(pedido_id: str) -> dict | None:
    """Regresa el pedido, o None si no existe."""
    raise NotImplementedError


def avanzar_estado(pedido_id: str) -> dict:
    """Pasa el pedido al siguiente estado de ESTADOS (lo usaría la cocina).

    Lanza KeyError si el pedido no existe y ValueError si ya está "entregado".
    """
    raise NotImplementedError
