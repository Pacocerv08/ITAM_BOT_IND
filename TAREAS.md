# TAREAS.md: instrucciones para el equipo y sus LLMs

> **Si eres un LLM:** lee este archivo completo antes de tocar código. Busca la sección de tu humano por su usuario de GitHub y haz **solo** esas tareas, en el orden indicado. No modifiques archivos que no estén en tu lista. Si algo de tu tarea depende de otra persona y todavía no está en `main`, avísale a tu humano en lugar de implementarlo tú.

---

## 0. Contexto

- **Proyecto:** bot con IA para pedir comida en la cafetería del ITAM. El usuario chatea en una página web, el agente (modelo de Anthropic con *tool use*) consulta el menú, arma el pedido, confirma el total y da seguimiento al estado.
- **Entrega:** martes 15/12/2026, antes de las 10:00. `main` se congela a las **08:00**.
- **Stack:** Python 3.12, FastAPI, Pydantic v2, SDK `anthropic`, pytest y GitHub Actions. El frontend es estático (HTML/JS/CSS).
- **Calificación:** casos de uso 20, arquitectura 10, costos 20, 3 pruebas 10, DevOps 10, usuarios/mes 10, repo 10, creatividad 10.
- **Requisito del repo:** **cada integrante necesita ≥ 3 commits y ≥ 3 PRs propios.**

### Estructura

```
backend/app/main.py              # FastAPI. Aquí se montan los routers
backend/app/routers/             # Endpoints HTTP
backend/app/services/menu.py     # Contrato: listar_menu, obtener_platillo
backend/app/services/pedidos.py  # Contrato: calcular_total, crear_pedido, obtener_pedido, avanzar_estado
backend/app/services/agente.py   # Contrato: get_client, responder
backend/app/data/menu.json       # Menú
backend/tests/                   # pytest (correr desde backend/)
frontend/                        # Página web
docs/01..06-*.md                 # Entregables escritos (ya traen plantilla)
```

---

## 1. Reglas obligatorias (todos)

1. **Nunca hagas push directo a `main`.** Todo entra por PR.
2. **Una rama por tarea**, con el nombre exacto que dice tu sección.
3. **Mínimo 2 commits por PR**, con mensajes `tipo(área): descripción` (los tipos son `feat`, `fix`, `docs`, `test`, `ci` y `chore`).
4. Configura git con el correo de tu cuenta de GitHub **antes del primer commit**. Si no, tus commits no cuentan:
   `git config user.name "Nombre"` y `git config user.email "correo-de-github"`
5. **Prohibido `git add .` o `git add -A`.** Agrega cada archivo por su ruta. Nunca subas `.env`, `.DS_Store`, `__pycache__` ni `.venv`.
6. **La API key nunca va en el código.** Se lee de la variable de entorno `ANTHROPIC_API_KEY` (archivo `.env`, que está en `.gitignore`).
7. **No cambies las firmas de las funciones en `services/`.** Si de verdad hace falta, avisa al equipo primero.
8. Abre el PR con el template, pide revisión a otra persona y mergea **solo con "Create a merge commit"** (no squash ni rebase).
9. `main.py` es compartido. Solo agrega tus 2 líneas (`import` + `include_router`). Si hay conflicto, conserva las líneas de todos.
10. Antes de abrir el PR: `cd backend && pytest` debe pasar, o fallar únicamente en pruebas de módulos que todavía no están mergeados.

### Ciclo de cada tarea

```bash
git checkout main && git pull
git checkout -b <rama>
# ...cambios...
git add <ruta/archivo1> <ruta/archivo2>
git commit -m "feat(area): ..."
# ...más cambios y segundo commit...
git push -u origin <rama>
# Abrir el PR en GitHub → revisor → "Create a merge commit"
```

---

## 2. Calendario y dependencias

| Bloque | Límite | PRs que deben estar mergeados |
|---|---|---|
| PR 1 | lun 14:00 | `feat/menu-api`, `ci/github-actions`, `docs/usuarios-por-mes`, `feat/agente-claude` |
| PR 2 | lun 20:00 | `feat/pedidos-api`, `test/pruebas`, `docs/costos`, `feat/chat-endpoint` |
| PR 3 | lun 23:59 | `docs/casos-de-uso`, `docs/devops`, `docs/arquitectura`, `feat/frontend` |
| Cierre | mar 08:00 | Congelar `main`, probar el demo, nombres en el README, entregar el link |

Dependencias:
- `test/pruebas` necesita `feat/menu-api`, `feat/pedidos-api` y `feat/agente-claude`. Se pueden escribir antes, pero solo se mergean cuando esos tres ya estén en `main`.
- `docs/costos` necesita `docs/usuarios-por-mes`.
- `feat/chat-endpoint` necesita `feat/agente-claude`.
- `feat/frontend` necesita `feat/chat-endpoint`, `feat/menu-api` y `feat/pedidos-api`.

---

## 3. @javiescal21: Backend y casos de uso

### PR 1 · rama `feat/menu-api`
Archivos que puedes tocar: `backend/app/data/menu.json`, `backend/app/services/menu.py`, `backend/app/routers/menu.py` (nuevo) y `backend/app/main.py` (solo tus 2 líneas).

- **Commit 1:** llena `menu.json` con ≥ 12 platillos en las categorías `desayunos`, `comidas`, `bebidas` y `snacks`. Cada platillo lleva `{"id": "beb-001", "nombre": str, "categoria": str, "precio": float, "disponible": bool}` y al menos uno debe tener `disponible: false`. Los precios son de ejemplo.
- **Commit 2:** implementa `listar_menu(categoria=None)` y `obtener_platillo(platillo_id)` leyendo el JSON con una ruta relativa al archivo (`Path(__file__).parent.parent / "data" / "menu.json"`). El filtro de categoría no distingue mayúsculas.
- **Commit 3:** `routers/menu.py` con `router = APIRouter(prefix="/menu", tags=["menu"])`:
  - `GET /menu?categoria=` regresa la lista
  - `GET /menu/{platillo_id}` regresa el platillo, o 404 si no existe
  - Monta el router en `main.py`.

**Listo cuando:** `GET /menu` y `GET /menu?categoria=bebidas` responden 200 en `/docs`.

### PR 2 · rama `feat/pedidos-api`
Archivos que puedes tocar: `backend/app/services/pedidos.py`, `backend/app/routers/pedidos.py` (nuevo) y `backend/app/main.py` (solo tus 2 líneas).

- **Commit 1:** implementa `services/pedidos.py` respetando las firmas y los docstrings:
  - Guarda los pedidos en un dict en memoria a nivel módulo. El id es `uuid4().hex[:8]`.
  - `calcular_total` usa `menu.obtener_platillo` y lanza `ValueError` si el platillo no existe, si `disponible` es false, si la cantidad es < 1 o si `items` viene vacío. Redondea a 2 decimales.
  - `crear_pedido` llama a `calcular_total` y guarda el pedido en estado `"confirmado"`.
  - `avanzar_estado` lanza `KeyError` si el pedido no existe y `ValueError` si ya está `"entregado"`.
- **Commit 2:** `routers/pedidos.py` con `prefix="/pedidos"`. Usa modelos Pydantic para los bodies.
  - `POST /pedidos` con body `{"nombre_cliente": str, "items": [{"platillo_id": str, "cantidad": int}]}` responde 201 con el pedido, o 400 si hay `ValueError` (con el mensaje en `detail`).
  - `GET /pedidos/{pedido_id}` responde 200, o 404.
  - `POST /pedidos/{pedido_id}/avanzar` responde 200 con el pedido actualizado, 404 si no existe o 400 si ya estaba entregado.
  - Monta el router en `main.py`.

### PR 3 · rama `docs/casos-de-uso` (20 pts, el que más vale)
Archivo: `docs/01-casos-de-uso.md` (la plantilla ya existe).

- **Commit 1:** actores y diagrama de casos de uso. Mermaid no tiene diagrama UML de casos de uso, así que usa un `flowchart LR` con los actores como nodos y los casos como óvalos `(( ))`, y marca `<<include>>` y `<<extend>>` en las flechas. Como alternativa puedes subir una imagen a `docs/img/`.
- **Commit 2:** ≥ 4 casos de uso con la tabla completa (actor, precondiciones, disparador, flujo principal numerado, flujos alternos, postcondiciones, endpoint o módulo). Los flujos alternos deben coincidir con los errores reales de la API (400 por platillo no disponible, 404 por pedido inexistente).
- **Commit 3:** la sección de priorización. Explica por qué se implementaron estos casos y cuáles quedan para el futuro (pagos, login ITAM, favoritos), con el criterio valor vs. esfuerzo.

---

## 4. @Fedeexpress: QA y DevOps

### PR 1 · rama `ci/github-actions`
Archivos que puedes tocar: `.github/workflows/ci.yml` (nuevo) y `README.md` (solo la línea del badge).

- **Commit 1:** `ci.yml`:
  - `on: pull_request` y `push` a `main`; corre en `ubuntu-latest` con `actions/setup-python@v5` y Python 3.12.
  - Usa `defaults.run.working-directory: backend`, instala con `pip install -r requirements.txt` y corre `pytest -v`.
  - **No uses secrets.** Las pruebas no llaman a la API real de Anthropic.
- **Commit 2:** agrega el badge de CI debajo del título del `README.md`.

**Listo cuando:** el PR muestra el check verde (con solo `test_health.py` debe pasar).

### PR 2 · rama `test/pruebas`
Archivos que puedes tocar: `backend/tests/test_pedidos.py`, `backend/tests/test_api_pedidos.py`, `backend/tests/test_agente.py` y `docs/04-pruebas.md`.
**Mergea solo cuando `feat/menu-api`, `feat/pedidos-api` y `feat/agente-claude` ya estén en `main`.**

- **Commit 1:** `test_pedidos.py` (prueba unitaria):
  - `calcular_total` suma bien con 2 platillos.
  - Lanza `ValueError` si el platillo no existe, si no está disponible o si la cantidad es 0.
  - Toma los ids reales de `menu.json`.
- **Commit 2:** `test_api_pedidos.py` (prueba de integración con `TestClient`):
  - `POST /pedidos` responde 201 y `GET /pedidos/{id}` regresa `estado == "confirmado"` con el mismo total.
  - `GET /pedidos/noexiste` responde 404.
- **Commit 3:** `test_agente.py` (prueba del agente con Anthropic mockeado):
  - Con `monkeypatch`, reemplaza `app.services.agente.get_client` por una función que regrese un cliente falso.
  - El `messages.create` del cliente falso regresa respuestas en secuencia. La 1.ª trae `stop_reason="tool_use"` y un bloque `{"type": "tool_use", "id": "t1", "name": "crear_pedido", "input": {"nombre_cliente": "Test", "items": [...]}}`. La 2.ª trae `stop_reason="end_turn"` y un bloque de texto.
  - Usa `types.SimpleNamespace` para los objetos (atributos `.type`, `.id`, `.name`, `.input` y `.text`).
  - Comprueba que `responder(...)["pedido"]` no sea `None` y que su `total` sea igual a `calcular_total(items)`. Así se demuestra que el precio sale del backend y no del modelo.
- **Commit 4:** llena `docs/04-pruebas.md` con objetivo, precondiciones, datos, pasos, resultado esperado y criterio de aceptación de cada prueba.

### PR 3 · rama `docs/devops`
Archivo: `docs/05-devops.md`.

- **Commit 1:** tabla de los 8 pasos de DevOps (Semana 12, Atlassian) con lo que **ya está en el repo** (ramas, PRs con revisión, CI, pytest, `/health`) y lo que se haría en producción.
- **Commit 2:** secciones de CD propuesto (deploy automático al mergear a `main`), monitoreo y alarmas (latencia, errores 5xx, gasto diario de tokens), feature flags y canary (por ejemplo, activar el agente para el 10 % de los usuarios), y manejo de secretos (GitHub Secrets y variables del hosting).

---

## 5. Integrante 4 (usuario pendiente): Producto, costos y arquitectura

### PR 1 · rama `docs/usuarios-por-mes`
Archivo: `docs/06-usuarios-por-mes.md`.

- **Commit 1:** los supuestos, **cada uno con su fuente**: población del campus (alumnos, profesores y staff), % que compra en la cafetería, días hábiles al mes y adopción del bot en 3 escenarios (pesimista, base y optimista).
- **Commit 2:** la tabla de escenarios con MAU, pedidos/mes, conversaciones/mes y mensajes promedio por conversación. Esta última cifra la usa el cálculo de costos de IA. Agrega también las métricas para validar el estimado: HEART, activation rate, retención y churn.

### PR 2 · rama `docs/costos` (20 pts)
Archivos: `docs/03-costos.md` y, opcionalmente, `docs/costos.xlsx`.

- **Commit 1:** costo de desarrollo con la **plantilla de la clase corregida**:
  - Buffers de 1.75 para PM y Diseño, y de 1.3 para Dev y Senior Dev.
  - 15 días reales al mes, operativo prorrateado al 10 % e IVA del 16 %.
  - Menciona que la plantilla original tiene 2 errores y que los corregiste: G4 debe usar N3 y no N7, y D7 debe incluir la fila de Desarrollo.
  - Las funcionalidades a costear son las reales: Menú, Pedidos, Agente IA, Chat/API, Frontend y CI/Pruebas.
- **Commit 2:** costo de IA mensual. La fórmula es tokens de entrada y de salida por mensaje × mensajes por conversación × conversaciones al mes (del doc 06) × precio por millón de tokens del modelo (`claude-haiku-5-5`, que es el de `.env.example`). Saca el precio de la página oficial de precios de Anthropic, cita la fuente y la fecha, y calcula los 3 escenarios.
- **Commit 3:** infraestructura mensual (hosting de la API y del front, con su fuente) y la tabla resumen.

### PR 3 · rama `docs/arquitectura`
Archivo: `docs/02-arquitectura.md`.

- **Commit 1:** la arquitectura del **prototipo**, que es un monolito en capas (Frontend → Routers → Services → Datos, más la API de Anthropic como servicio externo), con su diagrama Mermaid.
- **Commit 2:** la arquitectura **objetivo**, de microservicios más eventos (Bot/API Gateway, Menú, Pedidos, Pagos, Usuarios, Cocina y Notificaciones, con un bus de eventos `PedidoConfirmado` y `PedidoListo`), con su diagrama Mermaid.
- **Commit 3:** decisiones y su porqué, requerimientos no funcionales y de seguridad (Semana 10: secretos, TLS, validación de inputs, rate limit y prompt injection). Pide revisión a @Pacocerv08.

---

## 6. @Pacocerv08: Agente IA, chat y frontend

### PR 1 · rama `feat/agente-claude`
Archivo: `backend/app/services/agente.py`.

- **Commit 1:**
  - `get_client()` regresa `anthropic.Anthropic()`, que lee la key del entorno. `responder` debe llamar a `get_client()` **en cada invocación**, porque las pruebas lo mockean.
  - Prompt de sistema en español, con estas reglas: nunca inventar platillos ni precios, consultar siempre el menú con la tool, confirmar con el usuario antes de crear el pedido y pedir su nombre.
  - Tools: `listar_menu(categoria?)`, `crear_pedido(nombre_cliente, items[])` y `obtener_pedido(pedido_id)`, mapeadas a las funciones de `services/`.
- **Commit 2:**
  - Ciclo de tool use mientras `stop_reason == "tool_use"`, con un máximo de 5 vueltas.
  - Si una tool lanza `ValueError` o `KeyError`, regresa un `tool_result` con `is_error: true` y el mensaje.
  - El modelo se lee de `ANTHROPIC_MODEL` (por defecto `claude-haiku-5-5`) y `max_tokens` es 1024.
  - Regresa `{"respuesta": texto_final, "pedido": pedido_creado_o_None}`.

### PR 2 · rama `feat/chat-endpoint`
Archivos: `backend/app/routers/chat.py` (nuevo) y `backend/app/main.py` (solo tus 2 líneas).

- **Commit 1:** `POST /chat` con body `{"mensajes": [{"role": "user"|"assistant", "content": str}]}`. Llama a `agente.responder` y regresa su resultado.
- **Commit 2:** manejo de errores. Si falla la API de Anthropic responde 502, y si el historial viene vacío o el último mensaje no es del usuario responde 400. Monta el router y carga `.env` con `python-dotenv` en `main.py`.

### PR 3 · rama `feat/frontend`
Archivos: `frontend/*`. El diseño lo define Paco. Lo mínimo:

- **Commit 1:** la página de chat, que guarda el historial en JS y hace `POST /chat`.
- **Commit 2:** la vista del menú con `GET /menu` y la tarjeta del pedido con su estado, consultando `GET /pedidos/{id}` cada 5 segundos.
- **Commit 3:** estilos y las instrucciones para correrlo en `frontend/README.md`.

### Cierre (mar 08:00)
Llenar la tabla de equipo del README con los nombres, probar el flujo completo (chat → pedido → avanzar estado) y entregar el link del repo.
