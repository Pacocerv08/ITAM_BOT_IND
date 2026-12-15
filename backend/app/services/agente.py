"""Agente con modelo de Anthropic. Dueño: @Pacocerv08 (PR: feat/agente-claude).

El agente usa tool use: el modelo decide cuándo llamar a las funciones de
services/menu.py y services/pedidos.py. Los precios y totales SIEMPRE salen
del backend, nunca del modelo.
"""

import json
import os

from app.services import menu, pedidos

MODELO_DEFAULT = "claude-sonnet-5-5"
MAX_TOKENS = 1024
MAX_VUELTAS = 5

SYSTEM_PROMPT = """Eres el asistente de la cafetería del ITAM. Ayudas a alumnos, profes y staff a pedir comida por chat.

Reglas:
- Nunca inventes platillos, precios ni disponibilidad. Para cualquier dato del menú usa la tool `listar_menu`.
- Para decir un total usa `cotizar_pedido`; no hagas cuentas tú.
- Antes de crear un pedido: confirma los platillos, las cantidades y el total, y pide el nombre de la persona. Solo llama a `crear_pedido` cuando diga que sí.
- Si un platillo no está disponible, dilo y sugiere algo parecido del menú.
- Si te dicen cuánto tiempo o dinero tienen (p. ej. "tengo 10 min y 80 pesos"), recomienda opciones que quepan.
- Para saber cómo va un pedido usa `obtener_pedido` con su id. Se paga en caja al recoger.
- Solo hablas de la cafetería. Si te piden otra cosa, regresa amablemente al tema.
- Responde en español, corto y amigable. Precios en pesos mexicanos (MXN).
"""

TOOLS = [
    {
        "name": "listar_menu",
        "description": "Regresa los platillos del menú con id, nombre, categoría, precio (MXN) y disponibilidad. Opcionalmente filtra por categoría.",
        "input_schema": {
            "type": "object",
            "properties": {
                "categoria": {
                    "type": "string",
                    "description": "Categoría a filtrar: plato o bebida.",
                }
            },
        },
    },
    {
        "name": "cotizar_pedido",
        "description": "Calcula el total de un pedido SIN crearlo. Úsala para confirmar el total con el usuario.",
        "input_schema": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "platillo_id": {"type": "string"},
                            "cantidad": {"type": "integer", "minimum": 1},
                        },
                        "required": ["platillo_id", "cantidad"],
                    },
                }
            },
            "required": ["items"],
        },
    },
    {
        "name": "crear_pedido",
        "description": "Crea el pedido. Solo úsala cuando el usuario ya confirmó los platillos, el total y dio su nombre.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nombre_cliente": {"type": "string"},
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "platillo_id": {"type": "string"},
                            "cantidad": {"type": "integer", "minimum": 1},
                        },
                        "required": ["platillo_id", "cantidad"],
                    },
                },
            },
            "required": ["nombre_cliente", "items"],
        },
    },
    {
        "name": "obtener_pedido",
        "description": "Regresa un pedido con su estado: pendiente (en cocina), lista (ya puede recogerlo) o cancelada.",
        "input_schema": {
            "type": "object",
            "properties": {"pedido_id": {"type": "string"}},
            "required": ["pedido_id"],
        },
    },
]


def get_client():
    """Regresa un cliente anthropic.Anthropic() (lee ANTHROPIC_API_KEY del entorno).

    responder() la llama en cada invocación: las pruebas la reemplazan
    con monkeypatch por un cliente falso.
    """
    import anthropic

    return anthropic.Anthropic()


def _ejecutar_tool(nombre: str, args: dict):
    """Corre la tool pedida por el modelo y regresa su resultado (dict o lista)."""
    if nombre == "listar_menu":
        return menu.listar_menu(args.get("categoria"))
    if nombre == "cotizar_pedido":
        return {"total": pedidos.calcular_total(args["items"])}
    if nombre == "crear_pedido":
        return pedidos.crear_pedido(args["items"], args["nombre_cliente"])
    if nombre == "obtener_pedido":
        pedido = pedidos.obtener_pedido(args["pedido_id"])
        if pedido is None:
            raise KeyError(f"No existe el pedido {args['pedido_id']}")
        return pedido
    raise ValueError(f"Tool desconocida: {nombre}")


def responder(mensajes: list[dict]) -> dict:
    """Recibe el historial [{"role": "user"|"assistant", "content": str}, ...].

    Regresa {"respuesta": str, "pedido": dict | None}. `pedido` trae el pedido
    creado en este turno, si hubo uno.
    """
    client = get_client()
    modelo = os.getenv("ANTHROPIC_MODEL", MODELO_DEFAULT)
    historial = [{"role": m["role"], "content": m["content"]} for m in mensajes]
    pedido_creado = None

    for _ in range(MAX_VUELTAS):
        resp = client.messages.create(
            model=modelo,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=historial,
        )

        if resp.stop_reason != "tool_use":
            texto = "".join(b.text for b in resp.content if b.type == "text").strip()
            return {"respuesta": texto, "pedido": pedido_creado}

        # El modelo pidió una o más tools: las corremos y le regresamos los resultados.
        historial.append({"role": "assistant", "content": resp.content})
        resultados = []
        for bloque in resp.content:
            if bloque.type != "tool_use":
                continue
            try:
                salida = _ejecutar_tool(bloque.name, bloque.input)
                if bloque.name == "crear_pedido":
                    pedido_creado = salida
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": bloque.id,
                    "content": json.dumps(salida, ensure_ascii=False),
                })
            except (ValueError, KeyError) as e:
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": bloque.id,
                    "content": str(e),
                    "is_error": True,
                })
        historial.append({"role": "user", "content": resultados})

    return {
        "respuesta": "Perdón, me trabé armando tu pedido. ¿Me lo repites?",
        "pedido": pedido_creado,
    }
