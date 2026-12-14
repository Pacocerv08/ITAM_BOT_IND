"""Fixtures compartidas. Ninguna prueba toca la red: Supabase se reemplaza aquí."""

import pytest

from app.services import menu, pedidos

# Mismo formato que la tabla `items` de Lovable Cloud
ITEMS_FALSOS = [
    {"id": 1, "name": "Torta de milanesa", "price": 65, "kind": "plato", "available": True},
    {"id": 2, "name": "Chilaquiles", "price": 70, "kind": "plato", "available": True},
    {"id": 3, "name": "Café americano", "price": 25, "kind": "bebida", "available": True},
    {"id": 4, "name": "Molletes", "price": 55, "kind": "plato", "available": False},
]


@pytest.fixture
def bd_falsa(monkeypatch):
    """Reemplaza las funciones que tocan Supabase por una base en memoria.

    Regresa la lista `orders`: cada fila que llegó a `_insert_order`, ya con
    `id` y `status`, para que las pruebas revisen qué se mandó a la base.
    """
    orders: list[dict] = []

    def fetch_items():
        return [dict(fila) for fila in ITEMS_FALSOS]

    def insert_order(fila):
        nueva = {**fila, "id": len(orders) + 1, "status": "pendiente"}
        orders.append(nueva)
        return nueva

    def fetch_order(order_id):
        return next((o for o in orders if o["id"] == int(order_id)), None)

    monkeypatch.setattr(menu, "_fetch_items", fetch_items)
    monkeypatch.setattr(pedidos, "_insert_order", insert_order)
    monkeypatch.setattr(pedidos, "_fetch_order", fetch_order)
    return orders
