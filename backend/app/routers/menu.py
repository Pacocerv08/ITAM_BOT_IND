"""Endpoints del menú. Dueño: @javiescal21 (PR: feat/menu-api)."""

from fastapi import APIRouter, HTTPException

from app.services import menu

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("")
def listar(categoria: str | None = None) -> list[dict]:
    """Lista el menú. `categoria` es opcional: 'plato', 'bebida' (o en plural)."""
    return menu.listar_menu(categoria)


@router.get("/{platillo_id}")
def obtener(platillo_id: str) -> dict:
    """Regresa un platillo por id, o 404 si no existe."""
    platillo = menu.obtener_platillo(platillo_id)
    if platillo is None:
        raise HTTPException(status_code=404, detail=f"No existe el platillo {platillo_id}")
    return platillo
