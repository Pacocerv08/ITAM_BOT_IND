# Arquitectura — 10 pts

> Dueño: @davidlem548-jpg · Rama: `docs/arquitectura` · Revisa: @Pacocerv08

## Prototipo (lo que entregamos)

El prototipo tiene **4 piezas**. Dos ya existían (la app de Lovable y su base de datos) y dos las agregamos en este repo (la API con el agente y su conexión con Anthropic).

| Pieza | Tecnología | Dónde vive | Qué hace |
|---|---|---|---|
| **App web** | React + TanStack, hecha en Lovable | https://cafecito-order-flow.lovable.app | **Vista Cliente:** menú, carrito, "Confirmar pedido", ticket que se actualiza solo y el botón del asistente. **Vista Cocina** (con contraseña): pedidos pendientes, marcar `lista` o `cancelada` y apagar platillos |
| **Base de datos** | Lovable Cloud (Supabase Postgres), expuesta por PostgREST | Lovable Cloud | Tablas `items` (menú) y `orders` (pedidos). Es la **única fuente de verdad** de precios, disponibilidad y estados |
| **API con el agente** | FastAPI (Python 3.12) | Render, https://itam-bot-api.onrender.com | `POST /chat` (agente), `GET /menu`, `POST /pedidos`, `GET /pedidos/{id}` y `GET /health`. Adentro vive el agente con sus tools |
| **Modelo de IA** | API de Anthropic, `claude-sonnet-5-5` con tool use | Servicio externo | Entiende el mensaje y decide qué tool llamar. No toca la base: solo pide tools y el backend las ejecuta |

### Diagrama

```mermaid
flowchart LR
    alumno["👤 Alumno/cliente"]
    cocina["👤 Personal de cocina"]

    subgraph lovable["Lovable"]
        cliente["Vista Cliente<br/>menú, carrito, ticket<br/>y botón del asistente"]
        vcocina["Vista Cocina<br/>pedidos y platillos"]
    end

    subgraph cloud["Lovable Cloud · Supabase Postgres"]
        items[("items")]
        orders[("orders")]
    end

    subgraph render["Render · API FastAPI"]
        chat["POST /chat"]
        agente["Agente<br/>agente.responder"]
        tools["Tools<br/>listar_menu · cotizar_pedido<br/>crear_pedido · obtener_pedido"]
        servicios["services/menu.py<br/>services/pedidos.py"]
    end

    anthropic(["API de Anthropic<br/>claude-sonnet-5-5"])

    alumno --> cliente
    cocina --> vcocina

    cliente -->|"lee y escribe directo<br/>(PostgREST)"| items
    cliente -->|"crea pedidos del carrito<br/>y lee el ticket"| orders
    vcocina -->|"cambia estado y<br/>disponibilidad"| orders
    vcocina --> items

    cliente -->|"HTTPS: historial del chat"| chat
    chat --> agente
    agente <-->|"mensajes + definición de tools"| anthropic
    agente --> tools --> servicios
    servicios -->|"httpx → /rest/v1"| items
    servicios -->|"httpx → /rest/v1"| orders
```

### Flujos

**1. Pedido con el carrito (CU-02).** La app lee `items` y escribe en `orders` **directo** en Supabase. No pasa por nuestra API.

**2. Pedido por chat (CU-01).** Es el flujo que agrega este proyecto:

```mermaid
sequenceDiagram
    actor A as Alumno
    participant F as App (Lovable)
    participant API as API /chat (Render)
    participant AG as Agente
    participant C as Anthropic
    participant DB as Supabase

    A->>F: "quiero una torta de milanesa y un café, soy Ana"
    F->>API: POST /chat {mensajes}
    API->>AG: responder(mensajes)
    AG->>C: messages.create(system, tools, historial)
    C-->>AG: tool_use listar_menu
    AG->>DB: GET /rest/v1/items
    DB-->>AG: platillos con precio y disponibilidad
    AG->>C: tool_result + pide cotizar
    C-->>AG: tool_use cotizar_pedido
    Note over AG: el total lo calcula el backend<br/>con los precios de items
    AG->>C: tool_result {total: 85}
    C-->>AG: texto: "Son $85, ¿confirmo?"
    AG-->>F: {respuesta, pedido: null}
    A->>F: "sí"
    F->>API: POST /chat {mensajes}
    AG->>C: historial con el "sí"
    C-->>AG: tool_use crear_pedido
    AG->>DB: POST /rest/v1/orders (lines, total, customer_name)
    DB-->>AG: fila con id y status pendiente
    AG-->>F: {respuesta, pedido}
    Note over F,DB: el pedido aparece en la vista Cocina
```

**3. La cocina marca el pedido (CU-04).** La vista Cocina actualiza `orders.status` en Supabase. El ticket del cliente lo ve solo, y el agente lo lee con `obtener_pedido` si le preguntan.

### Por qué esta forma

Es una **arquitectura en capas** dentro de la API: `routers/` (HTTP y validación) → `services/` (reglas de negocio: precios, totales, validar disponibilidad) → acceso a datos (`_fetch_items`, `_insert_order`, `_fetch_order`). El agente es un servicio más que **usa** a los otros; no tiene acceso directo a la base. Esa separación permite que las pruebas reemplacen la capa de datos y el cliente de Anthropic sin tocar la red (ver [04-pruebas.md](04-pruebas.md)).

## Arquitectura objetivo (producción)

Cuando el bot crezca a todas las cafeterías del campus, con pago en línea, login ITAM y notificaciones (lo que quedó para el futuro en [01-casos-de-uso.md](01-casos-de-uso.md)), la API única se separa en **microservicios que se comunican por eventos**. Es la arquitectura que diseñamos en noviembre, ajustada a lo que ya construimos.

| Servicio | Responsabilidad | Datos propios | Publica | Escucha |
|---|---|---|---|---|
| **API Gateway** | Punto de entrada único: autenticación, rate limit, CORS y ruteo | — | — | — |
| **Menú** | Platillos, precios, categorías y disponibilidad | `items` | `PlatilloAgotado` | `PedidoCreado` (para descontar inventario) |
| **Pedidos** | Cotizar, crear pedidos y su ciclo de vida (`pendiente` → `lista` / `cancelada`) | `orders` | `PedidoCreado`, `PedidoListo`, `PedidoCancelado` | `PagoAprobado` |
| **Pagos** | Cobro en línea con una pasarela externa | `payments` | `PagoAprobado`, `PagoRechazado` | `PedidoCreado` |
| **Usuarios** | Login con la cuenta ITAM, perfil y favoritos | `users` | `UsuarioRegistrado` | — |
| **Notificaciones** | Avisar al alumno por push o correo | `notifications` | — | `PedidoListo`, `PedidoCancelado`, `PagoRechazado` |
| **Agente** | El chat: modelo de Anthropic con tool use. Sus tools llaman a las APIs de Menú y Pedidos, nunca a sus bases | historial de conversaciones | — | `PlatilloAgotado` (para no ofrecerlo) |
| **Cocina** (front) | La vista Cocina de hoy, consumiendo Pedidos y Menú | — | — | `PedidoCreado` (para mostrarlo en tiempo real) |

```mermaid
flowchart LR
    app["App web<br/>Cliente y Cocina"]
    gw["API Gateway<br/>auth · rate limit · CORS"]

    subgraph servicios["Microservicios"]
        menu["Menú"]
        pedidos["Pedidos"]
        pagos["Pagos"]
        usuarios["Usuarios"]
        notif["Notificaciones"]
        agente["Agente"]
    end

    bus{{"Bus de eventos<br/>PedidoCreado · PedidoListo<br/>PedidoCancelado · PagoAprobado<br/>PlatilloAgotado"}}

    dbm[("BD Menú")]
    dbp[("BD Pedidos")]
    dbpa[("BD Pagos")]
    dbu[("BD Usuarios")]
    anth(["API de Anthropic"])
    pasarela(["Pasarela de pago"])
    sso(["Login ITAM"])

    app --> gw
    gw --> menu & pedidos & pagos & usuarios & agente
    agente -->|"tools por HTTP"| menu
    agente -->|"tools por HTTP"| pedidos
    agente --> anth
    pagos --> pasarela
    usuarios --> sso

    menu --- dbm
    pedidos --- dbp
    pagos --- dbpa
    usuarios --- dbu

    pedidos -.->|"PedidoCreado · PedidoListo"| bus
    pagos -.->|"PagoAprobado"| bus
    menu -.->|"PlatilloAgotado"| bus
    bus -.-> notif
    bus -.-> pedidos
    bus -.-> menu
    bus -.-> agente
```

### Los dos eventos principales

**`PedidoCreado`.** Lo publica Pedidos cuando se registra un pedido, sin importar si vino del chat o del carrito.

```json
{"evento": "PedidoCreado", "pedido_id": "128", "usuario_id": "u_123",
 "lines": [{"item_id": 1, "name": "Torta de milanesa", "price": 65, "qty": 1},
           {"item_id": 7, "name": "Café", "price": 20, "qty": 1}],
 "total": 85, "canal": "chat", "ts": "2026-12-15T13:05:00-06:00"}
```

- **Pagos** inicia el cobro si el usuario eligió pago en línea.
- **Menú** descuenta inventario y, si un platillo se acaba, publica `PlatilloAgotado`.
- **Cocina** lo muestra en tiempo real.

**`PedidoListo`.** Lo publica Pedidos cuando la cocina marca el pedido como `lista`.

```json
{"evento": "PedidoListo", "pedido_id": "128", "usuario_id": "u_123", "ts": "2026-12-15T13:14:00-06:00"}
```

- **Notificaciones** le avisa al alumno que ya puede recogerlo, en lugar de que tenga que estar viendo el ticket.

### Cómo se llega desde el prototipo

1. **Ya está:** la lógica de negocio separada por dominio en `services/menu.py` y `services/pedidos.py`, y el agente usando esas funciones como tools. Cada módulo es el embrión de un microservicio.
2. Sacar las escrituras de la app al backend (ver el riesgo de RLS abajo). Así toda escritura pasa por el servicio de Pedidos y se puede publicar `PedidoCreado`.
3. Agregar el bus de eventos (por ejemplo, Supabase Realtime o una cola administrada) y el servicio de Notificaciones, que es el que más valor agrega con menos riesgo.
4. Separar Menú y Pedidos en servicios propios cuando haya más de una cafetería o el equipo crezca a más de un squad.

## Decisiones y por qué
<!-- Por qué capas en el prototipo, por qué migrar a microservicios+eventos al escalar, por qué Sonnet (calidad de respuesta vs costo) -->

## Requerimientos no funcionales y seguridad
<!-- Semana 10: API key en secretos, TLS, validación de inputs, límite de tokens/rate limit, prompt injection -->
