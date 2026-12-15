# ITAM Bot — Cafetería

[![CI](https://github.com/Pacocerv08/ITAM_BOT_IND/actions/workflows/ci.yml/badge.svg)](https://github.com/Pacocerv08/ITAM_BOT_IND/actions/workflows/ci.yml)

Bot con IA para pedir comida en la cafetería del ITAM, integrado en la app web de la cafetería (Lovable + Lovable Cloud). El usuario escribe lo que se le antoja en lenguaje natural ("algo rápido y barato antes de mi clase de las 11"), el agente (modelo de Anthropic) consulta el menú, arma el pedido, confirma el total y da seguimiento al estado.

Proyecto final de **Ingeniería de Software — ITAM, otoño 2026**.

- **App publicada:** https://cafecito-order-flow.lovable.app
- **Código de la app web (Lovable):** https://github.com/Pacocerv08/cafecito-order-flow
- **API del bot:** https://itam-bot-api.onrender.com/docs

## Equipo

| Integrante | GitHub | Rol |
|---|---|---|
| Francisco Emilio Cervantes Silva | @Pacocerv08 | Tech lead · Agente IA · Frontend |
| Javier Escalante Bracho | @javiescal21 | Backend · Casos de uso |
| Diego Federico Romero Miravete | @Fedeexpress | QA · DevOps |
| José David Lemarroy Acuña | @davidlem548-jpg | Producto · Costos · Arquitectura |

## Entregables

| Entregable | Puntos | Dónde |
|---|---|---|
| Casos de uso | 20 | [docs/01-casos-de-uso.md](docs/01-casos-de-uso.md) |
| Arquitectura | 10 | [docs/02-arquitectura.md](docs/02-arquitectura.md) |
| Costos (incluye IA) | 20 | [docs/03-costos.md](docs/03-costos.md) |
| Definición de 3 pruebas | 10 | [docs/04-pruebas.md](docs/04-pruebas.md) · `backend/tests/` |
| Prácticas de DevOps | 10 | [docs/05-devops.md](docs/05-devops.md) · `.github/workflows/` |
| Usuarios estimados por mes | 10 | [docs/06-usuarios-por-mes.md](docs/06-usuarios-por-mes.md) |
| Repositorio (3 commits y 3 PRs por integrante) | 10 | Este repo |
| Creatividad | 10 | Agente con IA + web funcional |

## Estructura

```
backend/
  app/
    main.py            # FastAPI: arranca la app y monta routers
    routers/           # Endpoints HTTP (menu, pedidos, chat)
    services/          # Lógica de negocio (menu, pedidos, agente). Menú y pedidos viven en Lovable Cloud
  tests/               # Pruebas con pytest
frontend/              # Cómo se conecta la app web. Su código: github.com/Pacocerv08/cafecito-order-flow
docs/                  # Entregables escritos
```

## Correr en local

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # y pon tu ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

- API: http://localhost:8000/docs
- Pruebas: `pytest` (desde `backend/`)

## Cómo contribuir

Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de tu primer PR. Las tareas de cada quien están en [TAREAS.md](TAREAS.md).
