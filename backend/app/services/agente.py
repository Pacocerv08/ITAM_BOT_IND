"""Agente con modelo de Anthropic. Dueño: @Pacocerv08 (PR: feat/agente-claude).

El agente usa tool use: el modelo decide cuándo llamar a las funciones de
services/menu.py y services/pedidos.py. Nunca inventa precios.
"""


def get_client():
    """Regresa un cliente anthropic.Anthropic() (lee ANTHROPIC_API_KEY del entorno).

    responder() debe llamarla en cada invocación: las pruebas la reemplazan
    con monkeypatch por un cliente falso.
    """
    raise NotImplementedError


def responder(mensajes: list[dict]) -> dict:
    """Recibe el historial [{"role": "user"|"assistant", "content": str}, ...].

    Regresa {"respuesta": str, "pedido": dict | None}. `pedido` trae el pedido
    creado en este turno, si hubo uno.
    """
    raise NotImplementedError
