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

Fórmulas (los números redondean a personas o pedidos enteros):

- **Compradores al mes** = 7,430 × 60 % = **4,458** (igual en los 3 escenarios)
- **MAU** (usuarios activos mensuales de la app) = compradores × adopción de la app
- **Pedidos/mes** = MAU × 8
- **Pedidos por chat/mes** = pedidos/mes × % por chat
- **Conversaciones/mes** = pedidos por chat × 1.25
- **Mensajes al mes** = conversaciones × 4 mensajes por conversación. Es el número de llamadas a `POST /chat`

| Escenario | Adopción de la app | % por chat | MAU | Pedidos/mes | Pedidos por chat/mes | Conversaciones/mes | Mensajes promedio por conversación | Mensajes al mes |
|---|---|---|---|---|---|---|---|---|
| Pesimista | 15 % | 20 % | 669 | 5,352 | 1,070 | 1,338 | 4 | 5,352 |
| **Base** | 30 % | 35 % | **1,337** | **10,696** | **3,744** | **4,680** | **4** | **18,720** |
| Optimista | 50 % | 50 % | 2,229 | 17,832 | 8,916 | 11,145 | 4 | 44,580 |

Las columnas **Conversaciones/mes** y **Mensajes promedio por conversación** son las que usa el costo de IA en [03-costos.md](03-costos.md).

**Revisión de cordura:**

- En el escenario base salen unos **535 pedidos de la app por día hábil** (10,696 / 20) y unos **187 por chat** (3,744 / 20). Si casi todos caen en las 3 horas de comida, son unos 60 pedidos por chat por hora pico, que equivalen a unos **310 mensajes** a `POST /chat` por hora (18,720 mensajes / 20 días / 3 horas). La API en Render los aguanta sin problema: el cuello de botella es la latencia de Anthropic, no el servidor.
- Los 4,458 compradores hacen en total unos 1,780 pedidos al día (con o sin app). Con 50 % de adopción en el optimista, la app se queda con la mitad de esos pedidos. Más que eso exigiría que la cocina cambie su operación, así que lo tomamos como techo razonable.

## Métricas para validar el estimado

Los supuestos marcados como "estimado del equipo" se validan en el primer mes de uso real. Usamos el marco **HEART** (Semana 10) para la experiencia y las métricas de negocio de la Semana 11 para el crecimiento.

### HEART

| Dimensión | Objetivo (Goal) | Señal (Signal) | Métrica (Metric) | De dónde sale |
|---|---|---|---|---|
| **Happiness** | Que pedir por chat se sienta más fácil que hacer fila | El usuario califica la conversación al final | CSAT: % de 👍 en "¿Te ayudó el asistente?" (meta ≥ 80 %) | Nuevo botón al cerrar el chat |
| **Engagement** | Que la app se use en el día a día | Pedidos por usuario | Pedidos por MAU al mes (supuesto S7: 8) y mensajes por conversación (supuesto S10: 4) | Tabla `orders` y logs de `POST /chat` |
| **Adoption** | Que los compradores prueben la app y el chat | Primer pedido de un usuario nuevo | MAU / compradores (supuesto: 15-50 %) y % de pedidos por chat (supuesto: 20-50 %) | Tabla `orders` (campo de canal, ver abajo) |
| **Retention** | Que regresen la semana siguiente | Usuario con pedidos en 2 semanas seguidas | % de usuarios de la semana *n* que vuelven a pedir en la semana *n+1* | Tabla `orders` |
| **Task success** | Que el chat termine en un pedido correcto | Conversación con `pedido` no nulo en la respuesta | % de conversaciones que terminan en pedido (supuesto S9: 80 %), % de pedidos cancelados por cocina y tiempo de la primera pregunta al pedido creado | Respuesta de `POST /chat` y estado en `orders` |

### Métricas de negocio

| Métrica | Definición | Meta inicial | Qué supuesto valida |
|---|---|---|---|
| **Activation rate** | Usuarios nuevos que crean su primer pedido en los primeros 7 días ÷ usuarios nuevos que abrieron la app | ≥ 40 % | S7 y la adopción de la app |
| **Retención a 30 días** | Usuarios que pidieron en el mes *m* y vuelven a pedir en el mes *m+1* ÷ usuarios del mes *m* | ≥ 60 % | Que el MAU no se desinfle después de la novedad |
| **Churn mensual** | 1 − retención a 30 días: usuarios del mes *m* que no piden en *m+1* | ≤ 40 % | Lo mismo, visto como pérdida |
| **% de pedidos por chat** | Pedidos con canal `chat` ÷ pedidos totales de la app | 20-50 % según escenario | La adopción del chat contra el carrito |
| **Costo de IA por pedido por chat** | Gasto del mes en Anthropic ÷ pedidos por chat | ≈ $0.055 USD (ver 03-costos.md) | S9 y S10: si sube, hay más mensajes o más conversaciones sin pedido de lo supuesto |

### Lo que falta para medirlas

- **Un identificador de usuario.** Hoy `orders` solo guarda `customer_name`, que no es único ("Ana"). Para retención y churn se necesita un id estable. Mientras llega el login ITAM (está en el futuro, ver priorización en [01-casos-de-uso.md](01-casos-de-uso.md)), se puede guardar un id anónimo en el `localStorage` del navegador y mandarlo con cada pedido.
- **El canal del pedido.** Un campo `channel` (`'chat'` o `'carrito'`) en `orders` para separar los dos caminos. Hoy se puede aproximar porque los pedidos por chat los crea la API.
- **Logs de conversación.** Registrar en `POST /chat` cuántos mensajes tuvo la conversación, si terminó en pedido y los tokens de `response.usage`. Con eso se validan S9 y S10, y el costo real de IA.

**Regla de decisión:** si al cierre del primer mes el MAU real queda por debajo del escenario pesimista (669), se revisan los supuestos S6 y S7 antes de invertir en las funcionalidades futuras.
