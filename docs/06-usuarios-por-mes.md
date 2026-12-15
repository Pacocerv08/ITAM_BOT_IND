# Estimado de personas usándola por mes — 10 pts

> Dueño: @davidlem548-jpg · Rama: `docs/usuarios-por-mes` · **Va antes que costos**

Estimamos cuántas personas usarían la app de la cafetería, y en particular el chat con el agente, en un **mes de semestre**. La cifra que se lleva el resto del proyecto es **conversaciones al mes × mensajes por conversación**, porque es lo que determina el costo de IA en [03-costos.md](03-costos.md).

El cálculo es un embudo: de toda la comunidad del campus, cuántos compran en la cafetería, cuántos de esos usan la app y cuántos de sus pedidos pasan por el chat.

```mermaid
flowchart LR
    A["Comunidad del campus<br/>7,430 personas"] -->|"60 % compra en la cafetería"| B["Compradores al mes<br/>4,458"]
    B -->|"adopción de la app<br/>15 / 30 / 50 %"| C["Usuarios activos<br/>mensuales (MAU)"]
    C -->|"8 pedidos al mes"| D["Pedidos al mes"]
    D -->|"% por chat<br/>20 / 35 / 50 %"| E["Pedidos por chat"]
    E -->|"+25 % sin pedido"| F["Conversaciones<br/>al mes"]
```

## Supuestos (con fuente cada uno)

### Población y hábitos

| # | Supuesto | Valor | Fuente / justificación |
|---|---|---|---|
| S1 | Alumnos de licenciatura | 5,500 | ITAM, Dirección de Intercambio, página "¿Por qué ITAM?" (https://intercambio.itam.mx/es/alumnos-internacionales-por-que-itam): "aproximadamente 5,500 alumnos de licenciatura y 800 de maestría". Consultada el 14/12/2026 |
| S2 | Alumnos de maestría | 800 | Misma fuente que S1 |
| S3 | Profesores | 630 | Misma fuente que S1: unos 230 de tiempo completo y casi 400 de asignatura |
| S4 | Staff administrativo y de servicios | 500 | **Estimado del equipo.** No encontramos una cifra pública. Usamos unas 0.8 personas de staff por profesor. Es el supuesto más débil, pero solo pesa el 7 % de la población |
| S5 | **Comunidad total del campus** | **7,430** | S1 + S2 + S3 + S4 |
| S6 | % de la comunidad que compra en la cafetería al menos una vez al mes | 60 % | **Estimado del equipo** (no hay dato público). Es conservador: muchos alumnos pasan el día completo en Río Hondo, pero una parte trae comida de casa o come fuera del campus. Se valida en el primer mes con los pedidos reales de la tabla `orders` (ver métricas) |
| S7 | Pedidos al mes de quien usa la app | 8 (2 por semana) | **Estimado del equipo.** Supone que quien adopta la app la usa en sus días de clase más largos, no en cada comida |
| S8 | Días hábiles al mes | 20 | 5 días × 4 semanas, el mismo valor que usa la plantilla de costos de la clase (Semanas 8-9). Los semestres del ITAM son de unas 16 semanas; en vacaciones (diciembre, Semana Santa y verano) el uso casi desaparece. Por eso todo el estimado es por **mes de semestre** |
| S9 | Conversaciones que no terminan en pedido | +25 % sobre los pedidos por chat | **Estimado del equipo.** Cubre preguntas del menú o del estado del ticket (CU-03 por chat) y pedidos abandonados (CU-01, flujo alterno A5 en [01-casos-de-uso.md](01-casos-de-uso.md)) |
| S10 | Mensajes del usuario por conversación | 4 | Sale del flujo de la prueba de fuego del proyecto: (1) "quiero una torta de milanesa y un café, soy Ana" → el bot cotiza y pide confirmar; (2) "sí" → el bot crea el pedido. Le sumamos 2 mensajes de margen para cambios, preguntas o platillos agotados. Cada mensaje del usuario es una llamada a `POST /chat` |

### Adopción del chat contra el carrito (3 escenarios)

La app ofrece dos caminos para pedir: el **carrito** (CU-02) y el **chat con el agente** (CU-01). Los dos terminan en la misma tabla `orders`. Separamos dos tasas: qué parte de los compradores adopta la app y qué parte de sus pedidos hace por chat.

| Escenario | Adopción de la app (de los compradores) | % de pedidos por chat (contra carrito) | Justificación |
|---|---|---|---|
| Pesimista | 15 % | 20 % | Solo innovadores y adoptadores tempranos, que en la curva de difusión de innovaciones de Rogers son el 16 % de una población (2.5 % + 13.5 %). El chat se prueba como novedad, pero el carrito sigue siendo lo conocido |
| Base | 30 % | 35 % | A medio camino entre los adoptadores tempranos (16 %) y el inicio de la mayoría temprana. El chat gana terreno en pedidos con más de un platillo o con restricciones ("tengo 10 min y 80 pesos"), donde ahorra clics |
| Optimista | 50 % | 50 % | Llega a toda la mayoría temprana (16 % + 34 % = 50 % en la curva de Rogers). Supone que la cafetería promueve la app (QR en las mesas y una fila para recoger pedidos de la app) y que el chat se usa igual que el carrito |

Fuente de las proporciones de adopción: Rogers, E. M. (2003). *Diffusion of Innovations* (5.ª ed.). Free Press. Categorías de adoptadores: innovadores 2.5 %, adoptadores tempranos 13.5 %, mayoría temprana 34 %, mayoría tardía 34 % y rezagados 16 %.

## Cálculo
<!-- usuarios activos mensuales (MAU), pedidos/mes, conversaciones/mes, mensajes por conversación → esto alimenta el costo de IA en 03-costos.md -->

| Escenario | Adopción | MAU | Pedidos/mes | Conversaciones/mes |
|---|---|---|---|---|
| Pesimista | | | | |
| Base | | | | |
| Optimista | | | | |

## Métricas para validar el estimado
<!-- HEART (Semana 10) y métricas de negocio (Semana 11): activation rate, retención, churn -->
