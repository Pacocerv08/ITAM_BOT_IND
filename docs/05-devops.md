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

## Manejo de secretos
<!-- ANTHROPIC_API_KEY en GitHub Secrets / variables del hosting -->
