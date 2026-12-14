"""Servicio de menú. Dueño: @javiescal21 (PR: feat/menu-api).

Lee la tabla `items` de Lovable Cloud (Supabase), que es la MISMA que usa la app web.
Columnas: id (int), name (text), price (numeric), kind ('plato'|'bebida'), available (bool).

Config: SUPABASE_URL y SUPABASE_KEY del entorno (ver .env.example).
Contrato: no cambies las firmas sin avisar, porque el agente y las pruebas las usan.
"""

import os

import httpx


def _fetch_items() -> list[dict]:
    """Trae las filas crudas de `items`.

    GET {SUPABASE_URL}/rest/v1/items?select=*&order=id
    con headers {"apikey": KEY, "Authorization": f"Bearer {KEY}"}.
    Es la ÚNICA función de este módulo que toca la red: las pruebas la reemplazan.
    """
    # Se leen aquí y no al importar, para que las pruebas no necesiten .env
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_KEY"]
    resp = httpx.get(
        f"{url}/rest/v1/items",
        params={"select": "*", "order": "id"},
        headers={"apikey": key, "Authorization": f"Bearer {key}"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def _a_platillo(fila: dict) -> dict:
    """Convierte una fila de `items` al formato que usan el agente y la API."""
    return {
        "id": str(fila["id"]),
        "nombre": fila["name"],
        "categoria": fila["kind"],
        "precio": float(fila["price"]),
        "disponible": fila["available"],
    }


def _normalizar_categoria(categoria: str) -> str:
    """'Bebidas' -> 'bebida', 'PLATOS' -> 'plato'."""
    cat = categoria.strip().lower()
    if cat.endswith("s"):
        cat = cat[:-1]
    return cat


def listar_menu(categoria: str | None = None) -> list[dict]:
    """Regresa los platillos del menú.

    Cada platillo es un dict con: id (str), nombre (str), categoria ('plato'|'bebida'),
    precio (float, MXN), disponible (bool).
    Si se pasa `categoria`, filtra por ella sin distinguir mayúsculas
    (acepta también el plural: 'platos', 'bebidas').
    """
    platillos = [_a_platillo(fila) for fila in _fetch_items()]
    if categoria:
        cat = _normalizar_categoria(categoria)
        platillos = [p for p in platillos if p["categoria"].lower() == cat]
    return platillos


def obtener_platillo(platillo_id: str) -> dict | None:
    """Regresa un platillo por id (acepta "3" o 3), o None si no existe."""
    buscado = str(platillo_id).strip()
    for fila in _fetch_items():
        if str(fila["id"]) == buscado:
            return _a_platillo(fila)
    return None
