"""Prueba 2 (integración): POST /pedidos y GET /pedidos/{id} con Supabase mockeado."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

PEDIDO = {
    "nombre_cliente": "Ana",
    "items": [
        {"platillo_id": "1", "cantidad": 1},  # Torta de milanesa: 65
        {"platillo_id": "3", "cantidad": 2},  # Café americano: 2 x 25
    ],
}


def test_crear_pedido_manda_lines_con_formato_de_la_app(bd_falsa):
    r = client.post("/pedidos", json=PEDIDO)

    assert r.status_code == 201
    assert len(bd_falsa) == 1
    fila = bd_falsa[0]
    assert fila["lines"] == [
        {"item_id": 1, "name": "Torta de milanesa", "price": 65.0, "qty": 1},
        {"item_id": 3, "name": "Café americano", "price": 25.0, "qty": 2},
    ]
    assert fila["total"] == 115
    assert fila["customer_name"] == "Ana"
    assert r.json()["total"] == 115.0


def test_obtener_pedido_recien_creado_esta_pendiente(bd_falsa):
    pedido_id = client.post("/pedidos", json=PEDIDO).json()["id"]

    r = client.get(f"/pedidos/{pedido_id}")

    assert r.status_code == 200
    assert r.json()["estado"] == "pendiente"


def test_pedido_inexistente_da_404(bd_falsa):
    r = client.get("/pedidos/999")

    assert r.status_code == 404
