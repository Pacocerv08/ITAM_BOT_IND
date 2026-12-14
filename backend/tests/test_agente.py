"""Prueba 3 (agente): con Anthropic mockeado, el agente crea el pedido y el precio sale del backend."""

from types import SimpleNamespace

from app.services import agente
from app.services.pedidos import calcular_total

ITEMS = [
    {"platillo_id": "1", "cantidad": 1},  # Torta de milanesa
    {"platillo_id": "3", "cantidad": 1},  # Café americano
]


class ClienteFalso:
    """Imita anthropic.Anthropic(): messages.create regresa respuestas en secuencia."""

    def __init__(self, respuestas):
        self._respuestas = iter(respuestas)
        self.llamadas = []
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.llamadas.append(kwargs)
        return next(self._respuestas)


def test_agente_crea_pedido_con_total_del_backend(bd_falsa, monkeypatch):
    pide_tool = SimpleNamespace(
        stop_reason="tool_use",
        content=[
            SimpleNamespace(
                type="tool_use",
                id="toolu_1",
                name="crear_pedido",
                input={"nombre_cliente": "Test", "items": ITEMS},
            )
        ],
    )
    final = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Listo, tu pedido está en cocina.")],
    )
    cliente = ClienteFalso([pide_tool, final])
    monkeypatch.setattr(agente, "get_client", lambda: cliente)

    resultado = agente.responder(
        [{"role": "user", "content": "una torta de milanesa y un café, soy Test"}]
    )

    # El total sale de calcular_total (precios de la base), no de lo que diga el modelo
    assert resultado["pedido"]["total"] == calcular_total(ITEMS)
    assert resultado["pedido"]["estado"] == "pendiente"
    assert resultado["respuesta"] == "Listo, tu pedido está en cocina."
    assert len(bd_falsa) == 1 and bd_falsa[0]["customer_name"] == "Test"
    assert len(cliente.llamadas) == 2
