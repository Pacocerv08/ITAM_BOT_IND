"""Servicio de pedidos. Dueño: @javiescal21 (PR: feat/pedidos-api).

Escribe en la tabla `orders` de Lovable Cloud (Supabase), la MISMA que usa la app web.
Así, un pedido hecho por el bot aparece en la vista Cocina de la app.
Columnas: id (int), lines (jsonb), total (integer: mandar 105, no 105.0), status (text),
customer_name (text, puede ser null), created_at.
`lines` es una lista de {"item_id": int, "name": str, "price": float, "qty": int}.

Config: SUPABASE_URL y SUPABASE_KEY del entorno (ver .env.example).
Contrato: no cambies las firmas sin avisar, porque el agente y las pruebas las usan.
"""

import os

import httpx

from app.services import menu

ESTADOS = ("pendiente", "lista", "cancelada")  # los que maneja la vista Cocina de la app


def _headers() -> dict:
    # Se lee aquí y no al importar, para que las pruebas no necesiten .env
    key = os.environ["SUPABASE_KEY"]
    return {"apikey": key, "Authorization": f"Bearer {key}"}


def _insert_order(fila: dict) -> dict:
    """Inserta una fila en `orders` y regresa la fila creada.

    POST {SUPABASE_URL}/rest/v1/orders con headers apikey/Authorization
    y "Prefer: return=representation". La respuesta es una lista: regresa [0].
    Toca la red: las pruebas la reemplazan.
    """
    resp = httpx.post(
        f"{os.environ['SUPABASE_URL']}/rest/v1/orders",
        json=fila,
        headers={**_headers(), "Prefer": "return=representation"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()[0]


def _fetch_order(order_id: int) -> dict | None:
    """Trae la fila cruda de un pedido, o None si no existe.

    GET {SUPABASE_URL}/rest/v1/orders?id=eq.{order_id}&select=*
    Toca la red: las pruebas la reemplazan.
    """
    resp = httpx.get(
        f"{os.environ['SUPABASE_URL']}/rest/v1/orders",
        params={"id": f"eq.{order_id}", "select": "*"},
        headers=_headers(),
        timeout=10,
    )
    resp.raise_for_status()
    filas = resp.json()
    return filas[0] if filas else None


def _armar_lineas(items: list[dict]) -> tuple[list[dict], float]:
    """Valida los items contra el menú y arma `lines` (formato de la app) y el total.

    Los precios SIEMPRE salen del menú, nunca de lo que mande el cliente o el modelo.
    """
    if not items:
        raise ValueError("El pedido no tiene platillos")
    lines = []
    total = 0.0
    for item in items:
        platillo_id = item.get("platillo_id")
        cantidad = item.get("cantidad")
        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad < 1:
            raise ValueError(f"Cantidad inválida para el platillo {platillo_id}: {cantidad}")
        platillo = menu.obtener_platillo(platillo_id)
        if platillo is None:
            raise ValueError(f"No existe el platillo {platillo_id}")
        if not platillo["disponible"]:
            raise ValueError(f"{platillo['nombre']} no está disponible por ahora")
        lines.append({
            "item_id": int(platillo["id"]),
            "name": platillo["nombre"],
            "price": platillo["precio"],
            "qty": cantidad,
        })
        total += platillo["precio"] * cantidad
    return lines, round(total, 2)


def _a_pedido(fila: dict) -> dict:
    """Convierte una fila de `orders` al formato que usan el agente y la API."""
    return {
        "id": str(fila["id"]),
        "nombre_cliente": fila.get("customer_name"),
        "items": fila["lines"],
        "total": float(fila["total"]),
        "estado": fila["status"],
    }


def calcular_total(items: list[dict]) -> float:
    """Suma precio x cantidad usando los precios de menu.obtener_platillo.

    `items` es una lista de {"platillo_id": str, "cantidad": int}.
    Lanza ValueError si items viene vacío, un platillo no existe, no está
    disponible o la cantidad es < 1. Redondea a 2 decimales.
    """
    _, total = _armar_lineas(items)
    return total


def crear_pedido(items: list[dict], nombre_cliente: str) -> dict:
    """Crea el pedido en estado "pendiente".

    Inserta {"lines": [...], "total": float, "customer_name": nombre_cliente}.
    Regresa {"id": str, "nombre_cliente": str, "items": lines, "total": float, "estado": str}.
    """
    lines, total = _armar_lineas(items)
    # En la base, orders.total es integer: 105.0 truena, 105 no (los precios son enteros)
    total_bd = int(total) if total.is_integer() else total
    fila = _insert_order({"lines": lines, "total": total_bd, "customer_name": nombre_cliente})
    return _a_pedido(fila)


def obtener_pedido(pedido_id: str) -> dict | None:
    """Regresa el pedido con el mismo formato que crear_pedido, o None si no existe."""
    try:
        order_id = int(str(pedido_id).strip())
    except ValueError:
        return None  # un id que no es número no puede existir en `orders`
    fila = _fetch_order(order_id)
    return _a_pedido(fila) if fila else None
