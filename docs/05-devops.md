# Prácticas de DevOps — 10 pts

> Dueño: @Fedeexpress · Rama: `docs/devops`

Seguimos los 8 pasos de la Semana 12 (Atlassian) para adoptar DevOps. Para cada uno decimos qué **ya está en este repo** y qué haríamos en producción.

| Paso | Qué ya hacemos en el repo | Qué haríamos en producción | ¿Ya en el repo? |
|---|---|---|---|
| 1. Escoger un componente | Empezamos con un solo componente nuevo: la API del agente (`backend/`, FastAPI). La app de Lovable ya existía y no la movimos; la API se conecta a ella por la misma base y por `POST /chat`. | Aplicar el mismo flujo a la app web (`frontend/`) y después a cada microservicio de la arquitectura objetivo (Menú, Pedidos, Pagos, etc.). | ✅ |
| 2. Metodología ágil (Scrum) | Un sprint corto con backlog en `TAREAS.md`: tareas por persona, dueño por archivo, dependencias y 3 entregas parciales (lun 14:00, 20:00 y 23:59) con congelamiento de `main` antes de la entrega. | Sprints de 1–2 semanas con planning, daily, review y retro; backlog priorizado por valor contra esfuerzo (ver 01-casos-de-uso.md). | ⚠️ Parcial |
| 3. Control de versiones en Git | Una rama por tarea (`feat/`, `docs/`, `test/`, `ci/`), nada de push directo a `main`, PRs con revisión de otra persona y "Create a merge commit" para conservar la autoría (ver `CONTRIBUTING.md`). | Lo mismo, más *branch protection* en `main`: PR obligatorio, 1 aprobación y CI en verde para poder mergear. | ✅ |
| 4. Ligar Git con el tracking del trabajo | Cada rama se llama igual que su tarea en `TAREAS.md`, y el template de PR (`.github/pull_request_template.md`) pide el entregable o tarea relacionada. | Un tablero (Jira o GitHub Projects) con un issue por tarea; las ramas llevan el id del issue y el PR lo cierra con `Closes #n`. | ⚠️ Parcial |
| 5. Escribir pruebas | 3 pruebas con pytest: unitaria (`calcular_total`), integración (`/pedidos` con `TestClient`) y del agente con Anthropic mockeado. No tocan la red ni gastan tokens (ver 04-pruebas.md). | Agregar pruebas de contrato contra un Supabase de staging, pruebas end-to-end del chat en la app y evaluaciones del agente con conversaciones reales. | ✅ |
| 6. CI/CD | **CI:** GitHub Actions (`.github/workflows/ci.yml`) corre `pytest -v` con Python 3.12 en cada PR y en cada push a `main`; el badge del README muestra el estado. **CD:** Render redespliega solo en cada merge a `main`, con la configuración versionada en `render.yaml`. | Un ambiente de staging antes de producción y que el deploy espere a que el CI pase. | ✅ |
| 7. Monitoreo y alarmas | `GET /health` como healthcheck de Render (`healthCheckPath` en `render.yaml`); logs del servicio en el dashboard de Render; tope de gasto mensual en el workspace de Anthropic. | Alarmas por healthcheck caído, tasa de errores 5xx, latencia de `/chat` y gasto diario de tokens (detalle abajo). | ⚠️ Parcial |
| 8. Feature flags / canary | Todavía no. Lo más cercano es que el modelo se cambia con la variable `ANTHROPIC_MODEL` sin tocar código. | Mostrar el botón de chat con un flag y liberarlo primero a un % de usuarios (canary), y apagarlo sin redesplegar si algo falla (detalle abajo). | ❌ |

## Entrega continua (CD)

```mermaid
flowchart LR
    A[Rama por tarea] --> B[Pull request]
    B --> C[CI: pytest en GitHub Actions]
    C -->|verde + revisión| D[Merge a main]
    D --> E[Render construye y despliega]
    E --> F{GET /health = 200}
    F -->|sí| G[Nueva versión en vivo]
    F -->|no| H[Render deja la versión anterior]
```

- **Render redespliega solo en cada merge a `main`.** No hay pasos manuales: en unos 3 minutos la versión nueva está en https://itam-bot-api.onrender.com.
- La configuración del servicio (root `backend`, comandos de build y arranque, Python 3.12.7, healthcheck y variables) está versionada en `render.yaml` como **infraestructura como código**. Si el servicio se borra, se recrea igual desde el repo.
- Render solo cambia el tráfico a la versión nueva cuando `/health` responde 200. Si el arranque falla, la versión anterior sigue en vivo.
- **Rollback:** en el dashboard de Render se puede regresar a cualquier deploy anterior con un clic, o revertir el merge en GitHub y dejar que se despliegue solo.
- La app de Lovable se publica desde Lovable; no depende del deploy de la API, solo de que `POST /chat` siga respondiendo igual.

## Monitoreo y alarmas

| Señal | Cómo se mide hoy | Alarma en producción |
|---|---|---|
| **Healthcheck** | Render llama a `GET /health` (`healthCheckPath` en `render.yaml`) | Un monitor externo (UptimeRobot o Better Stack) que pegue a `/health` cada minuto y avise si falla 2 veces seguidas. También evita que el plan free se duerma en horario de cafetería. |
| **Errores 5xx** | Logs del servicio en Render. `/chat` responde 502 cuando falla Anthropic o Supabase. | Alertar si más del 5 % de las respuestas en 5 minutos son 5xx. Un pico de 502 en `/chat` separa "se cayó Anthropic" de "se cayó la base" por el mensaje de error. |
| **Latencia del chat** | Tiempo de respuesta de `POST /chat` en las métricas de Render | Alertar si el p95 pasa de 10 s por 5 minutos (cada mensaje puede llevar hasta 5 llamadas a tools). |
| **Gasto diario de tokens** | Consola de Anthropic (uso por workspace) y tope de gasto mensual del workspace | Alertar si el gasto del día pasa de 2× el promedio, y al llegar al 80 % del tope mensual (ver 03-costos.md). Los límites del backend (40 mensajes por conversación, 1024 tokens por respuesta, 5 vueltas de tools) acotan el costo por conversación. |
| **Pedidos creados** | Tabla `orders` en Lovable Cloud | Alertar si en horario de cafetería pasa 1 hora sin pedidos nuevos, porque suele indicar que algo se rompió entre la app y la base. |

## Feature flags y canary

- **Flag del chat:** el botón de chat en la app de Lovable se muestra solo si el flag `chat_habilitado` está prendido (una fila en una tabla de configuración de Lovable Cloud, o un servicio como LaunchDarkly o PostHog). Si el agente se porta mal o el gasto se dispara, se apaga el flag y el botón desaparece **sin redesplegar**; el menú y el carrito siguen funcionando.
- **Canary:** al lanzar el chat, o al cambiar de modelo o de prompt, se muestra el botón solo al **10 % de los usuarios** (por ejemplo, con un hash del id de sesión). Se comparan contra el resto los errores 5xx, la latencia, el gasto de tokens y cuántas conversaciones terminan en pedido. Si todo va bien se sube a 50 % y luego a 100 %; si no, se regresa a 0 %.
- **Cambio de modelo:** el modelo ya se lee de `ANTHROPIC_MODEL`, así que probar otro (por ejemplo, Haiku para bajar costos) es cambiar una variable en Render, no el código. Con el canary se haría primero en una segunda instancia de la API que reciba solo una parte del tráfico.

## Manejo de secretos

| Secreto | Dónde vive | Dónde **no** vive |
|---|---|---|
| `ANTHROPIC_API_KEY` | Variables de entorno de Render (`sync: false` en `render.yaml`, se captura a mano en el dashboard) y el `.env` local de cada quien | El repo, el CI y el front |
| `SUPABASE_URL`, `SUPABASE_KEY` | Variables de entorno de Render y `.env` local | El repo (solo `.env.example` con valores de ejemplo) |

- **La API key nunca va en el front.** Todo el que abre la app podría verla en el navegador. Por eso el agente vive en el backend y el front solo llama a `POST /chat` (ver 02-arquitectura.md).
- `.env` está en `.gitignore` y la regla del equipo es agregar archivos por ruta, nunca con `git add .`, para no subirlo por accidente.
- **El CI no usa secrets:** las pruebas reemplazan Supabase y Anthropic con `monkeypatch`, así que un PR desde una rama cualquiera no puede filtrar ninguna llave.
- La key de Anthropic está en un **workspace propio con tope de gasto mensual**. Si se filtrara, el daño máximo está acotado; se revoca en la consola de Anthropic y se cambia en Render.
- En producción: rotar las llaves cada cierto tiempo, usar la `service_role` key de Supabase solo en el backend y activar el *secret scanning* de GitHub para bloquear pushes que traigan llaves.
