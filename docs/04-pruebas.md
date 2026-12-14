# Definición de 3 pruebas — 10 pts

> Dueño: @Fedeexpress · Rama: `test/pruebas`

Cada prueba se define aquí **y** se implementa en `backend/tests/`.

| # | Tipo | Qué valida | Archivo |
|---|---|---|---|
| 1 | Unitaria | `calcular_total` suma bien y rechaza platillos inexistentes, no disponibles o cantidad < 1 | `tests/test_pedidos.py` |
| 2 | Integración (API) | `POST /pedidos` crea el pedido y `GET /pedidos/{id}` lo regresa con estado "pendiente" (Supabase mockeado) | `tests/test_api_pedidos.py` |
| 3 | Agente (con Anthropic mockeado) | Cuando el modelo pide la tool `crear_pedido`, el agente sí crea el pedido y no inventa precios | `tests/test_agente.py` |

> La prueba 3 mockea el cliente de Anthropic. Así el CI corre sin API key y sin gastar tokens.

## Cómo correrlas

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

El CI (`.github/workflows/ci.yml`) corre lo mismo en cada pull request y en cada push a `main`. No necesita secrets.

## Datos compartidos: fixture `bd_falsa`

Definido en `backend/tests/conftest.py`. Reemplaza con `monkeypatch` las tres funciones que tocan Supabase, así que **ninguna prueba usa la red**:

| Función real | Reemplazo |
|---|---|
| `menu._fetch_items` | Regresa 4 filas fijas con el formato de la tabla `items` |
| `pedidos._insert_order` | Guarda la fila en una lista en memoria, le asigna `id` y `status: "pendiente"` |
| `pedidos._fetch_order` | Busca el pedido en esa misma lista |

Menú falso:

| id | name | price | kind | available |
|---|---|---|---|---|
| 1 | Torta de milanesa | 65 | plato | ✅ |
| 2 | Chilaquiles | 70 | plato | ✅ |
| 3 | Café americano | 25 | bebida | ✅ |
| 4 | Molletes | 55 | plato | ❌ |

---

## Prueba 1 · Unitaria: `calcular_total`

| Campo | Detalle |
|---|---|
| **Objetivo** | Verificar que el total de un pedido se calcula con los precios del menú y que los pedidos inválidos se rechazan antes de llegar a la base. |
| **Precondiciones** | Fixture `bd_falsa` activo (menú falso de 4 platillos). |
| **Datos de entrada** | a) `[{"platillo_id": "1", "cantidad": 2}, {"platillo_id": "3", "cantidad": 1}]` · b) platillo `"99"` · c) platillo `"4"` (no disponible) · d) platillo `"1"` con cantidad `0` |
| **Pasos** | 1. Llamar a `calcular_total` con cada entrada. 2. Revisar el valor regresado o la excepción lanzada. |
| **Resultado esperado** | a) `155.0` (2 × 65 + 1 × 25) · b) `ValueError` "No existe…" · c) `ValueError` "…no está disponible…" · d) `ValueError` "Cantidad inválida…" |
| **Criterio de aceptación** | Las 4 funciones de `test_pedidos.py` pasan. |

## Prueba 2 · Integración: endpoints de pedidos

| Campo | Detalle |
|---|---|
| **Objetivo** | Verificar de punta a punta (HTTP → router → servicio → base) que un pedido se crea con el formato que espera la vista Cocina y que se puede consultar. |
| **Precondiciones** | Fixture `bd_falsa` activo. App de FastAPI levantada con `TestClient` (sin servidor real). |
| **Datos de entrada** | `POST /pedidos` con `{"nombre_cliente": "Ana", "items": [{"platillo_id": "1", "cantidad": 1}, {"platillo_id": "3", "cantidad": 2}]}` |
| **Pasos** | 1. Hacer `POST /pedidos`. 2. Revisar la fila que llegó a `_insert_order`. 3. Hacer `GET /pedidos/{id}` con el id regresado. 4. Hacer `GET /pedidos/999`. |
| **Resultado esperado** | 1. `201`. 2. `lines` = `[{"item_id": 1, "name": "Torta de milanesa", "price": 65.0, "qty": 1}, {"item_id": 3, "name": "Café americano", "price": 25.0, "qty": 2}]`, `total` = `115` (entero, porque `orders.total` es integer) y `customer_name` = `"Ana"`. 3. `200` con `estado == "pendiente"`. 4. `404`. |
| **Criterio de aceptación** | Las 3 funciones de `test_api_pedidos.py` pasan. |

## Prueba 3 · Agente con Anthropic mockeado

| Campo | Detalle |
|---|---|
| **Objetivo** | Verificar que, cuando el modelo pide la tool `crear_pedido`, el agente ejecuta la tool, crea el pedido y el total sale del backend, no del modelo. |
| **Precondiciones** | Fixture `bd_falsa` activo. `agente.get_client` reemplazado con `monkeypatch` por un cliente falso: no hay API key ni llamadas reales a Anthropic. |
| **Datos de entrada** | Mensaje del usuario: "una torta de milanesa y un café, soy Test". Respuestas del cliente falso (bloques con `types.SimpleNamespace`), en orden: 1.ª `stop_reason="tool_use"` con un bloque `tool_use` de `crear_pedido` e input `{"nombre_cliente": "Test", "items": [{"platillo_id": "1", "cantidad": 1}, {"platillo_id": "3", "cantidad": 1}]}`; 2.ª `stop_reason="end_turn"` con el texto "Listo, tu pedido está en cocina." |
| **Pasos** | 1. Llamar a `agente.responder` con el historial. 2. Revisar el resultado y la base falsa. |
| **Resultado esperado** | `resultado["pedido"]["total"] == calcular_total(items)` (90.0), `estado == "pendiente"`, `respuesta` igual al texto final, 1 fila en la base con `customer_name == "Test"` y 2 llamadas al modelo. |
| **Criterio de aceptación** | `test_agente_crea_pedido_con_total_del_backend` pasa. |
