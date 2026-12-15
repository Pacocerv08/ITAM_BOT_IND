# TAREAS.md: instrucciones para el equipo y sus LLMs

> **Este archivo solo lo edita @Pacocerv08.** Nadie más lo modifica, ni para marcar tareas como hechas. Si algo no cuadra o te falta información, avísale a Paco.
>
> **Si eres un LLM:** lee este archivo completo antes de tocar código. Busca la sección de tu humano por su usuario de GitHub y haz **solo** esas tareas, en el orden indicado. No modifiques archivos que no estén en tu lista. Si algo de tu tarea depende de otra persona y todavía no está en `main`, avísale a tu humano en lugar de implementarlo tú.

---

## Equipo

| Integrante | GitHub | Sección |
|---|---|---|
| Francisco Cervantes (Paco) | @Pacocerv08 | 6 · Agente, chat, deploy y frontend |
| Javier Escalante (Javi) | @javiescal21 | 3 · Backend y casos de uso |
| Federico Romero (Fede) | @Fedeexpress | 4 · QA, CI y deploy |
| Jose David Lemarroy Acuña (David) | @davidlem548-jpg | 5 · Usuarios, costos y arquitectura |

---

## Estado al lunes 14/12, 20:45

| Qué | Estado |
|---|---|
| Base del repo, reglas y plan | ✅ en `main` |
| Agente con Claude (`agente.py`) | ✅ en `main` |
| Endpoint `POST /chat` (errores y CORS) | ✅ en `main` |
| API desplegada en Render | ✅ **en vivo:** https://itam-bot-api.onrender.com (`/health`, `/docs`). Se redespliega sola en cada merge a `main` |
| Botón de chat dentro de la app de Lovable | ✅ publicado en https://cafecito-order-flow.lovable.app |
| Columna `customer_name` en `orders` | ✅ ya existe en Lovable Cloud |
| Modelo | **`claude-sonnet-5-5`** (ya no Haiku) |
| API key de Anthropic | En un workspace propio con tope de gasto mensual |
| Menú y pedidos, más casos de uso (@javiescal21) | ✅ PRs #5, #6 y #10 |
| CI, `render.yaml`, pruebas y DevOps (@Fedeexpress) | ✅ PRs #7, #8 y #9. CI en verde |
| Usuarios por mes, costos y arquitectura (@davidlem548-jpg) | ✅ PRs #12, #13 y #14 (costo operativo y mensajes por hora pico corregidos después) |
| App web en Lovable con el chat (@Pacocerv08) | ✅ publicada en https://cafecito-order-flow.lovable.app. Su código vive en Lovable; `frontend/README.md` explica cómo se conecta |

**Prueba de fuego del proyecto:** en la app publicada, escribirle al chat "quiero una torta de milanesa y un café, soy Ana". El bot debe dar el total, confirmar y crear el pedido, y ese pedido debe aparecer en la vista Cocina.

---

## 0. Contexto

**Proyecto:** bot con IA para pedir comida en la cafetería del ITAM, metido **dentro de la app web de la cafetería**.

- **App web (ya existe, hecha en Lovable):** https://cafecito-order-flow.lovable.app
  - **Vista Cliente:** menú, carrito, "Confirmar pedido" y un ticket que se actualiza solo.
  - **Vista Cocina:** protegida con contraseña. Ve los pedidos pendientes, los marca como `lista` o `cancelada` y apaga los platillos que se acaban.
  - Usa **Lovable Cloud (Supabase)** como base de datos, con las tablas `items` y `orders`.
- **Lo que construimos en este repo:**
  1. Una **API en FastAPI con el agente** (modelo de Anthropic con *tool use*). Las tools del agente leen y escriben en **las mismas tablas** que la app. Así, un pedido hecho por chat aparece en la vista Cocina.
  2. Un **botón de chat** dentro de la app de Lovable que llama a `POST /chat` de la API.
  3. La API se **despliega en Render** para que la app publicada pueda hablar con ella.
  4. Los **entregables escritos** en `docs/`.
- **Entrega:** martes 15/12/2026, antes de las 10:00. `main` se congela a las **08:00**.
- **Calificación:** casos de uso 20, arquitectura 10, costos 20, 3 pruebas 10, DevOps 10, usuarios/mes 10, repo 10, creatividad 10.
- **Requisito del repo:** **cada integrante necesita ≥ 3 commits y ≥ 3 PRs propios.**

### Base de datos (Lovable Cloud / Supabase)

| Tabla | Columnas |
|---|---|
| `items` | `id` int, `name` text, `price` numeric, `kind` `'plato'` o `'bebida'`, `available` bool |
| `orders` | `id` int, `lines` jsonb, `total` **integer** (pesos enteros), `status` `'pendiente'`, `'lista'` o `'cancelada'`, `customer_name` text (puede ser null), `created_at` |

> **Ojo, `orders.total` es `integer`, no `numeric`.** Si mandas `105.0` en el insert, Supabase responde 400 (`invalid input syntax for type integer: "105.0"`). Hay que mandar `105`. `crear_pedido` ya lo convierte (PR #6), y la salida de la API sigue siendo `float`. Si simulan la base en las pruebas, guarden `total` como entero para parecerse a la real.

Cada elemento de `orders.lines` tiene la forma `{"item_id": int, "name": str, "price": float, "qty": int}`. Es el mismo formato que usa la app, y hay que respetarlo para que la vista Cocina lo muestre bien.

Se accede por la API REST de Supabase (PostgREST) usando `SUPABASE_URL` y `SUPABASE_KEY` (la publishable key, que ya viene en `.env.example`). Todas las llamadas llevan los headers `apikey: <KEY>` y `Authorization: Bearer <KEY>`.

### Estructura

```
backend/app/main.py              # FastAPI. Aquí se montan los routers
backend/app/routers/             # Endpoints HTTP
backend/app/services/menu.py     # Contrato: _fetch_items, listar_menu, obtener_platillo
backend/app/services/pedidos.py  # Contrato: _insert_order, _fetch_order, calcular_total, crear_pedido, obtener_pedido
backend/app/services/agente.py   # Contrato: get_client, responder
backend/tests/                   # pytest (correr desde backend/)
frontend/                        # Código de la app de Lovable (lo sube Paco)
docs/01..06-*.md                 # Entregables escritos (ya traen plantilla)
render.yaml                      # Deploy en Render (lo agrega Fede)
```

---

## 1. Reglas obligatorias (todos)

1. **Nunca hagas push directo a `main`.** Todo entra por PR.
   **No modifiques `TAREAS.md`**; lo mantiene Paco.
   **Sin `Co-Authored-By` ni "Generated with…"** en commits y PRs. Si usas Claude Code, pídele que no los agregue.
2. **Una rama por tarea**, con el nombre exacto que dice tu sección.
3. **Mínimo 2 commits por PR.** Los mensajes van cortos, en español y en minúsculas, diciendo qué cambiaste en concreto, como lo escribiría una persona: `filtro del menu por categoria`, `endpoint para crear pedidos`. Nada de prefijos `feat:`/`docs:` ni frases genéricas como "mejora la funcionalidad" o "implementa cambios".
4. Configura git con el correo de tu cuenta de GitHub **antes del primer commit**. Si no, tus commits no cuentan:
   `git config user.name "Nombre"` y `git config user.email "correo-de-github"`
5. **Prohibido `git add .` o `git add -A`.** Agrega cada archivo por su ruta. Nunca subas `.env`, `.DS_Store`, `__pycache__`, `.venv` ni `node_modules`.
6. **La API key de Anthropic nunca va en el código.** Se lee de la variable de entorno `ANTHROPIC_API_KEY` (archivo `.env`, que está en `.gitignore`).
7. **No cambies las firmas de las funciones en `services/`.** Si de verdad hace falta, avisa al equipo primero.
8. **Las pruebas nunca tocan la red.** Reemplazan `menu._fetch_items`, `pedidos._insert_order`, `pedidos._fetch_order` y `agente.get_client` con `monkeypatch`.
9. Abre el PR con el template, pide revisión a otra persona y mergea **solo con "Create a merge commit"** (no squash ni rebase).
10. `main.py` es compartido. Solo agrega tus 2 líneas (`import` + `include_router`). Si hay conflicto, conserva las líneas de todos.

### Ciclo de cada tarea

```bash
git checkout main && git pull
git checkout -b <rama>
# ...cambios...
git add <ruta/archivo1> <ruta/archivo2>
git commit -m "endpoint para crear pedidos"
# ...más cambios y segundo commit...
git push -u origin <rama>
# Abrir el PR en GitHub → "Create a merge commit"
```

---

## 2. Calendario y dependencias

| Bloque | Límite | PRs que deben estar mergeados |
|---|---|---|
| PR 1 | lun 14:00 | `feat/menu-api`, `ci/github-actions`, `docs/usuarios-por-mes`, `feat/agente-claude` |
| PR 2 | lun 20:00 | `feat/pedidos-api`, `test/pruebas`, `docs/costos`, `feat/chat-endpoint` |
| PR 3 | lun 23:59 | `docs/casos-de-uso`, `docs/devops`, `docs/arquitectura`, `feat/frontend` |
| Cierre | mar 08:00 | Congelar `main`, probar el demo en la app publicada, entregar el link |

Dependencias:
- `test/pruebas` necesita `feat/menu-api`, `feat/pedidos-api` y `feat/agente-claude`.
- `docs/costos` necesita `docs/usuarios-por-mes`.
- `feat/chat-endpoint` necesita `feat/agente-claude`.
- El deploy ya está hecho: cada merge a `main` se publica solo en Render en unos 3 minutos. Después de mergear, prueben su parte en https://itam-bot-api.onrender.com/docs.

---

## 3. @javiescal21: Backend (conexión con Lovable Cloud) y casos de uso

Usa `httpx` (ya está en `requirements.txt`). Lee `SUPABASE_URL` y `SUPABASE_KEY` con `os.environ` **dentro** de las funciones `_fetch_*` e `_insert_*`, no al importar el módulo, para que las pruebas puedan importarlo sin `.env`.

### PR 1 · rama `feat/menu-api`
Archivos que puedes tocar: `backend/app/services/menu.py`, `backend/app/routers/menu.py` (nuevo) y `backend/app/main.py` (solo tus 2 líneas).

- **Commit 1:** implementa `_fetch_items()` con `httpx.get(f"{URL}/rest/v1/items", params={"select": "*", "order": "id"}, headers=..., timeout=10)`. Llama a `raise_for_status()` y regresa el JSON.
- **Commit 2:** implementa `listar_menu` y `obtener_platillo` usando `_fetch_items()`.
  - Convierte cada fila a `{"id": str(fila["id"]), "nombre": fila["name"], "categoria": fila["kind"], "precio": float(fila["price"]), "disponible": fila["available"]}`.
  - El filtro de categoría no distingue mayúsculas y acepta el plural (`"bebidas"` → `"bebida"`).
  - `obtener_platillo` acepta `"3"` o `3`.
- **Commit 3:** `routers/menu.py` con `router = APIRouter(prefix="/menu", tags=["menu"])`:
  - `GET /menu?categoria=` regresa la lista
  - `GET /menu/{platillo_id}` regresa el platillo, o 404 si no existe
  - Monta el router en `main.py`.

**Listo cuando:** con tu `.env` lleno, `GET /menu` en `/docs` regresa los 7 platillos de la app (Torta de milanesa, Chilaquiles…).

### PR 2 · rama `feat/pedidos-api`
Archivos que puedes tocar: `backend/app/services/pedidos.py`, `backend/app/routers/pedidos.py` (nuevo) y `backend/app/main.py` (solo tus 2 líneas).

- **Commit 1:** `_insert_order(fila)`, que hace `httpx.post(f"{URL}/rest/v1/orders", json=fila, headers={..., "Prefer": "return=representation"})` y regresa `resp.json()[0]`. También `_fetch_order(order_id)`, que hace un GET con `params={"id": f"eq.{order_id}", "select": "*"}` y regresa `[0]`, o `None` si viene vacío.
- **Commit 2:** `calcular_total`, `crear_pedido` y `obtener_pedido`, respetando las firmas y los docstrings.
  - `calcular_total` lanza `ValueError` si `items` viene vacío, si un platillo no existe, si no está disponible o si la cantidad es < 1.
  - `crear_pedido` arma `lines` como `[{"item_id": int(id), "name": nombre, "price": precio, "qty": cantidad}]` y llama a `_insert_order({"lines": lines, "total": total, "customer_name": nombre_cliente})`.
  - Para la salida, convierte la fila a `{"id": str(fila["id"]), "nombre_cliente": fila.get("customer_name"), "items": fila["lines"], "total": float(fila["total"]), "estado": fila["status"]}`.
- **Commit 3:** `routers/pedidos.py` con `prefix="/pedidos"`. Usa modelos Pydantic para los bodies.
  - `POST /pedidos` con body `{"nombre_cliente": str, "items": [{"platillo_id": str, "cantidad": int}]}` responde 201, o 400 si hay `ValueError` (con el mensaje en `detail`).
  - `GET /pedidos/{pedido_id}` responde 200, o 404.
  - Monta el router en `main.py`.

**Listo cuando:** haces un `POST /pedidos` desde `/docs` y el pedido aparece en la vista Cocina de la app.

> La columna `customer_name` la agrega Paco en Lovable. Si todavía no existe cuando pruebes, avísale.

### PR 3 · rama `docs/casos-de-uso` (20 pts, el que más vale)
Archivo: `docs/01-casos-de-uso.md` (la plantilla ya existe).

- **Commit 1:** actores (Alumno/cliente, Personal de cocina y Agente IA) y el diagrama. Mermaid no tiene diagrama UML de casos de uso, así que usa un `flowchart LR` con los casos como óvalos `(( ))` y marca `<<include>>` y `<<extend>>` en las flechas.
- **Commit 2:** ≥ 4 casos de uso con la tabla completa (actor, precondiciones, disparador, flujo principal numerado, flujos alternos, postcondiciones, módulo):
  - **CU-01** Pedir por chat con el agente
  - **CU-02** Pedir con el menú y el carrito de la app
  - **CU-03** Consultar el estado del ticket
  - **CU-04** Cocina marca el pedido como lista o cancelada y apaga platillos

  Los flujos alternos deben coincidir con lo real: platillo no disponible, el menú cambió antes de confirmar, pedido inexistente.
- **Commit 3:** la sección de priorización, con valor vs. esfuerzo. Lo que queda para el futuro: pago en línea, login ITAM, favoritos y notificaciones.

---

## 4. @Fedeexpress: QA, CI y DevOps

### PR 1 · rama `ci/github-actions`
Archivos que puedes tocar: `.github/workflows/ci.yml` (nuevo), `render.yaml` (nuevo) y `README.md` (solo la línea del badge).

- **Commit 1:** `ci.yml`:
  - `on: pull_request` y `push` a `main`; corre en `ubuntu-latest` con `actions/setup-python@v5` y Python 3.12.
  - Usa `defaults.run.working-directory: backend`, instala con `pip install -r requirements.txt` y corre `pytest -v`.
  - **Sin secrets:** las pruebas no tocan la red.
- **Commit 2:** `render.yaml` en la raíz. El servicio de Render **ya existe** (Paco lo creó a mano). Este archivo deja la configuración versionada en el repo como *infraestructura como código*, así que debe coincidir exactamente con lo que está en Render:
  ```yaml
  services:
    - type: web
      name: itam-bot-api
      runtime: python
      rootDir: backend
      buildCommand: pip install -r requirements.txt
      startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
      healthCheckPath: /health
      envVars:
        - key: PYTHON_VERSION
          value: 3.12.7
        - key: ANTHROPIC_MODEL
          value: claude-sonnet-5-5
        - key: ANTHROPIC_API_KEY
          sync: false
        - key: SUPABASE_URL
          sync: false
        - key: SUPABASE_KEY
          sync: false
  ```
- **Commit 3:** el badge de CI debajo del título del `README.md`.

**Listo cuando:** el PR muestra el check verde.

### PR 2 · rama `test/pruebas`
Archivos que puedes tocar: `backend/tests/conftest.py`, `backend/tests/test_pedidos.py`, `backend/tests/test_api_pedidos.py`, `backend/tests/test_agente.py` y `docs/04-pruebas.md`.
**Mergea solo cuando `feat/menu-api`, `feat/pedidos-api` y `feat/agente-claude` ya estén en `main`.**

- **Commit 1:** `conftest.py` con un fixture `bd_falsa(monkeypatch)`:
  - Reemplaza `app.services.menu._fetch_items` por una función que regresa filas fijas, con el formato de la tabla `items`. Incluye uno con `available: False`.
  - Reemplaza `app.services.pedidos._insert_order` por una que guarda la fila en una lista, le asigna `id` y `status: "pendiente"`, y la regresa.
  - Reemplaza `app.services.pedidos._fetch_order` para que busque en esa lista.
- **Commit 2:** `test_pedidos.py` (prueba unitaria):
  - `calcular_total` suma bien con 2 platillos.
  - Lanza `ValueError` si el platillo no existe, si no está disponible o si la cantidad es 0.
- **Commit 3:** `test_api_pedidos.py` (prueba de integración con `TestClient`):
  - `POST /pedidos` responde 201, y la fila que llegó a `_insert_order` trae `lines` con el formato `{item_id, name, price, qty}` y el total correcto.
  - `GET /pedidos/{id}` regresa `estado == "pendiente"`.
  - `GET /pedidos/999` responde 404.
- **Commit 4:** `test_agente.py` (prueba del agente con Anthropic mockeado):
  - Con `monkeypatch`, reemplaza `app.services.agente.get_client` por un cliente falso cuyo `messages.create` regresa respuestas en secuencia. La 1.ª trae `stop_reason="tool_use"` y un bloque `tool_use` de `crear_pedido` con `{"nombre_cliente": "Test", "items": [...]}`. La 2.ª trae `stop_reason="end_turn"` y texto.
  - Usa `types.SimpleNamespace` para los bloques (atributos `.type`, `.id`, `.name`, `.input` y `.text`).
  - Comprueba que `responder(...)["pedido"]["total"] == calcular_total(items)`, para demostrar que el precio sale del backend y no del modelo.
  - Llena `docs/04-pruebas.md` con objetivo, precondiciones, datos, pasos, resultado esperado y criterio de aceptación de cada prueba.

### PR 3 · rama `docs/devops`
Archivo: `docs/05-devops.md`.

- **Commit 1:** tabla de los 8 pasos de DevOps (Semana 12, Atlassian) con lo que **ya está en el repo** (ramas, PRs, CI con pytest, deploy en Render con `render.yaml`, `/health` como healthcheck) y lo que se haría en producción.
- **Commit 2:** secciones de CD (Render redespliega solo al mergear a `main`), monitoreo y alarmas (healthcheck, errores 5xx, latencia del chat, gasto diario de tokens), feature flags y canary (por ejemplo, mostrar el botón de chat solo al 10 % de los usuarios), y manejo de secretos (variables de entorno de Render; nunca la API key en el front).

---

## 5. @davidlem548-jpg (Jose David Lemarroy Acuña): Producto, costos y arquitectura

### PR 1 · rama `docs/usuarios-por-mes`
Archivo: `docs/06-usuarios-por-mes.md`.

- **Commit 1:** los supuestos, **cada uno con su fuente**: población del campus (alumnos, profesores y staff), % que compra en la cafetería, días hábiles al mes y adopción del chat contra el carrito en 3 escenarios.
- **Commit 2:** la tabla de escenarios con MAU, pedidos/mes, pedidos por chat al mes y mensajes promedio por conversación. Esta última cifra la usa el cálculo de costos de IA. Agrega también las métricas para validar el estimado: HEART, activation rate, retención y churn.

### PR 2 · rama `docs/costos` (20 pts)
Archivos: `docs/03-costos.md` y, opcionalmente, `docs/costos.xlsx`.

- **Commit 1:** costo de desarrollo con la **plantilla de la clase corregida**:
  - Buffers de 1.75 para PM y Diseño, y de 1.3 para Dev y Senior Dev.
  - 15 días reales al mes, operativo prorrateado al 10 % e IVA del 16 %.
  - Menciona que corregiste los 2 errores de la plantilla: G4 debe usar N3 y no N7, y D7 debe incluir la fila de Desarrollo.
  - Las funcionalidades a costear son: App web (Lovable), Integración con base de datos, Agente IA, API/Chat, Deploy y CI/Pruebas.
- **Commit 2:** costo de IA mensual. La fórmula es tokens de entrada y de salida por mensaje × mensajes por conversación × conversaciones al mes (del doc 06) × precio por millón de tokens de **`claude-sonnet-5-5`**, que es el modelo que usamos. Toma el precio de la página oficial de precios de Anthropic, con fuente y fecha, y calcula los 3 escenarios. Agrega una fila de comparación con Haiku para justificar la elección. Menciona también el control de gasto: la API key vive en un workspace de Anthropic con tope mensual.
- **Commit 3:** infraestructura mensual: el plan de Lovable, el uso de Lovable Cloud y Render (plan free contra el de pago), cada uno con su fuente. Cierra con la tabla resumen.

### PR 3 · rama `docs/arquitectura`
Archivo: `docs/02-arquitectura.md`.

- **Commit 1:** la arquitectura **actual** con su diagrama Mermaid:
  - App web en Lovable (React + TanStack), con las vistas Cliente y Cocina.
  - Lovable Cloud (Supabase Postgres), con las tablas `items` y `orders`.
  - API en FastAPI desplegada en Render, que contiene el agente.
  - La API de Anthropic como servicio externo.
  - Flujos: la app lee y escribe en Supabase directo, el chat va app → `/chat` → agente → tools → Supabase.
- **Commit 2:** la arquitectura **objetivo** a escala: microservicios más eventos (Menú, Pedidos, Pagos, Usuarios, Notificaciones y Agente), con eventos `PedidoCreado` y `PedidoListo`, también con diagrama Mermaid.
- **Commit 3:** decisiones y su porqué:
  - Por qué el agente va en un backend y no en el front: la API key.
  - Por qué una sola base de datos compartida.
  - Por qué Sonnet: calidad de respuesta y de tool use contra costo, comparado con Haiku.

  Agrega también los requerimientos no funcionales y de seguridad (Semana 10): la publishable key contra la service key, RLS, la validación de inputs, el rate limit y el prompt injection. Pide revisión a @Pacocerv08.

  Incluye este **riesgo conocido** (el escáner de seguridad de Lovable lo marcó como crítico):
  > Las reglas de acceso (RLS) de `items` y `orders` permiten leer y escribir con la key pública.
  >
  > **Corrección en producción:** quitarle los permisos de escritura a la key pública, mover las escrituras a un backend que use la `service_role` key (guardada solo en variables de entorno de Render) y proteger la vista Cocina con autenticación real en lugar de una contraseña en el front.

  Controles que **ya existen**:
  - La API key solo vive en Render y tiene tope de gasto.
  - CORS limitado a la app de Lovable.
  - Máximo 40 mensajes por conversación, 1024 tokens por respuesta y 5 llamadas a tools por mensaje.
  - El bot se niega a hablar de temas fuera de la cafetería.
  - Los precios siempre salen de la base, nunca del modelo.

---

## 6. @Pacocerv08: Agente IA, chat, deploy y frontend

### ✅ Hecho
- `customer_name` en Lovable, la vista Cocina y el ticket.
- **PR #1** `docs/equipo-david`, **PR #2** `chore/plan-lovable`, **PR #3** `feat/agente-claude` y **PR #4** `feat/chat-endpoint`.
- Deploy en Render con la API key en un workspace con tope de gasto.
- Botón de chat en Lovable, publicado.

### PR 1 · rama `feat/agente-claude` ✅
Archivo: `backend/app/services/agente.py`. Agente con tool use:
- Tools: `listar_menu`, `cotizar_pedido`, `crear_pedido` y `obtener_pedido`.
- Ciclo de tool use con un máximo de 5 vueltas.
- `get_client()` se puede mockear.

### PR 2 · rama `feat/chat-endpoint` ✅
Archivos: `backend/app/routers/chat.py` (nuevo) y `backend/app/main.py`.

- **Commit 1:** `POST /chat` con body `{"mensajes": [{"role": "user"|"assistant", "content": str}]}`. Llama a `agente.responder` y regresa su resultado.
- **Commit 2:** manejo de errores, CORS y entorno:
  - Si falla la API de Anthropic responde 502; si el historial viene vacío o el último mensaje no es del usuario responde 400.
  - En `main.py`, carga `.env` con `python-dotenv` y limita CORS a `https://cafecito-order-flow.lovable.app`, `https://*.lovable.app` (preview) y `http://localhost:*`.

### Deploy ✅
Servicio `itam-bot-api` en Render (plan free, root `backend`, modelo `claude-sonnet-5-5`). Se redespliega solo en cada merge a `main`.

### PR · rama `chore/modelo-sonnet`
- **Commit 1:** el default del modelo pasa a Sonnet en `.env.example`, `agente.py` y la plantilla de arquitectura.
- **Commit 2:** este `TAREAS.md` actualizado.

### PR 3 · rama `feat/frontend`
- Conecta Lovable a GitHub (crea su propio repo) y copia el código a `frontend/` de este repo, sin `node_modules`, `.env` ni `dist`.
- **Commit 1:** el código de la app. **Commit 2:** el botón de chat. **Commit 3:** `frontend/README.md` con el link publicado y cómo correrlo.

### Cierre (mar 08:00)
Llenar la tabla del README con los nombres y abrir `/health` antes de presentar, porque el plan free de Render se duerme y tarda unos 50 segundos en despertar. Probar el flujo completo en la app publicada (chat → pedido → aparece en Cocina → lista) y entregar el link del repo.
