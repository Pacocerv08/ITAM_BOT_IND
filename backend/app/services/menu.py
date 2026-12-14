"""Servicio de menú. Dueño: @javiescal21 (PR: feat/menu-api).

Contrato: no cambies las firmas sin avisar, porque el agente y las pruebas las usan.
El menú vive en app/data/menu.json.
"""


def listar_menu(categoria: str | None = None) -> list[dict]:
    """Regresa los platillos disponibles.

    Cada platillo es un dict con: id (str), nombre (str), categoria (str),
    precio (float, MXN), disponible (bool).
    Si se pasa `categoria`, filtra por ella (sin distinguir mayúsculas).
    """
    raise NotImplementedError


def obtener_platillo(platillo_id: str) -> dict | None:
    """Regresa un platillo por id, o None si no existe."""
    raise NotImplementedError
