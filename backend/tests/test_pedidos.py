"""Prueba 1 (unitaria): calcular_total suma con los precios del menú y valida."""

import pytest

from app.services.pedidos import calcular_total


def test_suma_dos_platillos(bd_falsa):
    items = [
        {"platillo_id": "1", "cantidad": 2},  # Torta de milanesa: 2 x 65
        {"platillo_id": "3", "cantidad": 1},  # Café americano: 1 x 25
    ]
    assert calcular_total(items) == 155.0


def test_platillo_inexistente(bd_falsa):
    with pytest.raises(ValueError, match="No existe"):
        calcular_total([{"platillo_id": "99", "cantidad": 1}])


def test_platillo_no_disponible(bd_falsa):
    with pytest.raises(ValueError, match="no está disponible"):
        calcular_total([{"platillo_id": "4", "cantidad": 1}])


def test_cantidad_cero(bd_falsa):
    with pytest.raises(ValueError, match="Cantidad inválida"):
        calcular_total([{"platillo_id": "1", "cantidad": 0}])
