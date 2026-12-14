# Definición de 3 pruebas — 10 pts

> Dueño: @Fedeexpress · Rama: `test/pruebas`

Cada prueba se define aquí **y** se implementa en `backend/tests/`.

| # | Tipo | Qué valida | Archivo |
|---|---|---|---|
| 1 | Unitaria | `calcular_total` suma bien y rechaza platillos inexistentes o cantidad < 1 | `tests/test_pedidos.py` |
| 2 | Integración (API) | `POST /pedidos` crea el pedido y `GET /pedidos/{id}` lo regresa con estado "pendiente" (Supabase mockeado) | `tests/test_api_pedidos.py` |
| 3 | Agente (con Anthropic mockeado) | Cuando el modelo pide la tool `crear_pedido`, el agente sí crea el pedido y no inventa precios | `tests/test_agente.py` |

Para cada prueba, documenta: objetivo, precondiciones, datos de entrada, pasos, resultado esperado y criterio de aceptación.

> La prueba 3 mockea el cliente de Anthropic. Así el CI corre sin API key y sin gastar tokens.
