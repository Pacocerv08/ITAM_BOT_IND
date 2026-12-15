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
<!-- Microservicios + eventos (la que hicimos en noviembre): Bot/API Gateway, Menú, Pedidos, Pagos, Usuarios, Notificaciones, Cocina; bus de eventos (PedidoConfirmado, PedidoListo...) -->

## Decisiones y por qué
<!-- Por qué capas en el prototipo, por qué migrar a microservicios+eventos al escalar, por qué Sonnet (calidad de respuesta vs costo) -->

## Requerimientos no funcionales y seguridad
<!-- Semana 10: API key en secretos, TLS, validación de inputs, límite de tokens/rate limit, prompt injection -->
