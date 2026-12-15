# Casos de uso — 20 pts

> Dueño: @javiescal21 · Rama: `docs/casos-de-uso`

El sistema es la app web de la cafetería (hecha en Lovable, con vistas **Cliente** y **Cocina**) más el **agente de IA** que vive en nuestra API (`POST /chat`). Las dos partes leen y escriben en las mismas tablas de Lovable Cloud (`items` y `orders`), así que un pedido hecho por chat o por carrito llega igual a la vista Cocina.

## Actores

| Actor | Tipo | Quién es | Qué hace en el sistema |
|---|---|---|---|
| **Alumno/cliente** | Principal (humano) | Alumnos, profes y staff del ITAM que compran en la cafetería | Ve el menú, pide por chat o con el carrito y consulta su ticket. Paga en caja al recoger |
| **Personal de cocina** | Principal (humano) | Quien prepara los pedidos | Entra a la vista Cocina con contraseña, ve los pedidos pendientes, los marca como `lista` o `cancelada` y apaga los platillos que se acaban |
| **Agente IA** | Secundario (sistema) | El modelo de Anthropic (`claude-sonnet-5-5`) con tool use, dentro de la API en Render | Entiende lo que pide el cliente, consulta el menú (`listar_menu`), cotiza (`cotizar_pedido`), crea el pedido (`crear_pedido`) y da seguimiento (`obtener_pedido`). Nunca pone precios: salen de la base |

Fuera del alcance actual queda un **Administrador de cafetería** (editar el menú, precios y horarios). Hoy esas tareas se hacen directo en Lovable.

## Diagrama UML de casos de uso

Mermaid no tiene diagrama UML de casos de uso, así que usamos un `flowchart LR`: los actores son rectángulos, los casos de uso son óvalos y las relaciones `<<include>>` (siempre pasa) y `<<extend>>` (pasa solo a veces) van en flechas punteadas. La flecha de un `<<extend>>` va del caso opcional al caso base, como en UML.

```mermaid
flowchart LR
    cliente["👤 Alumno/cliente"]
    cocina["👤 Personal de cocina"]
    agente["🤖 Agente IA"]

    subgraph sistema["Cafetería ITAM: app web + API del bot"]
        cu01(("CU-01 Pedir por chat<br/>con el agente"))
        cu02(("CU-02 Pedir con el menú<br/>y el carrito"))
        cu03(("CU-03 Consultar el<br/>estado del ticket"))
        cu04(("CU-04 Marcar pedido lista<br/>o cancelada y apagar platillos"))

        menu(("Consultar menú"))
        cotizar(("Cotizar total"))
        registrar(("Registrar pedido<br/>en orders"))
        recomendar(("Recomendar por<br/>tiempo o presupuesto"))
        alternativa(("Sugerir alternativa<br/>a platillo agotado"))
        porchat(("Preguntar el estado<br/>por chat"))
    end

    cliente --- cu01
    cliente --- cu02
    cliente --- cu03
    cocina --- cu04
    cu01 --- agente
    porchat --- agente

    cu01 -.->|"#60;#60;include#62;#62;"| menu
    cu01 -.->|"#60;#60;include#62;#62;"| cotizar
    cu01 -.->|"#60;#60;include#62;#62;"| registrar
    cu02 -.->|"#60;#60;include#62;#62;"| menu
    cu02 -.->|"#60;#60;include#62;#62;"| registrar
    recomendar -.->|"#60;#60;extend#62;#62;"| cu01
    alternativa -.->|"#60;#60;extend#62;#62;"| cu01
    porchat -.->|"#60;#60;extend#62;#62;"| cu03
```

Cómo leerlo:

- **CU-01** siempre incluye consultar el menú, cotizar y registrar el pedido. Las recomendaciones por tiempo o presupuesto y la alternativa a un platillo agotado solo pasan si la conversación lo pide, por eso son `<<extend>>`.
- **CU-02** comparte con CU-01 consultar el menú y registrar el pedido: los dos canales terminan en la misma tabla `orders`.
- **CU-03** se puede hacer viendo el ticket en la app o, opcionalmente, preguntándole al bot.
- **CU-04** lo hace solo la cocina. Lo que cambia ahí (estado del pedido y disponibilidad) es lo que leen CU-01, CU-02 y CU-03.

## Casos de uso

Los cuatro casos están **implementados** y se pueden probar en la app publicada (https://cafecito-order-flow.lovable.app) y en la API (https://itam-bot-api.onrender.com/docs). Lo que queda para el futuro está en la sección de priorización.

### CU-01 — Pedir por chat con el agente

| Campo | Detalle |
|---|---|
| Actor principal | Alumno/cliente |
| Actores secundarios | Agente IA (modelo de Anthropic con tool use) |
| Precondiciones | 1. La API está en línea en Render (`/health` responde `ok`).<br>2. Hay al menos un platillo con `available = true` en `items`.<br>3. El cliente está en la vista Cliente de la app. |
| Disparador | El cliente abre el asistente (botón "Abrir asistente") y escribe lo que quiere, p. ej. "quiero una torta de milanesa y un café, soy Ana". |
| Flujo principal | 1. La app manda el historial a `POST /chat`.<br>2. El agente llama a `listar_menu` y relaciona lo que pidió el cliente con los platillos reales (torta de milanesa → id 1, café → id 7).<br>3. El agente llama a `cotizar_pedido`. El total lo calcula el backend con los precios de `items` ($65 + $20 = $85), nunca el modelo.<br>4. El agente le muestra al cliente los platillos, las cantidades y el total, y le pide confirmar. Si no sabe el nombre, lo pide.<br>5. El cliente confirma ("sí").<br>6. El agente llama a `crear_pedido`. El backend vuelve a validar cada platillo y registra la fila en `orders` con `status = 'pendiente'`, `customer_name` y `lines` en el formato de la app.<br>7. El agente responde con el número de pedido y el total, y le recuerda que se paga en caja al recoger.<br>8. El pedido aparece en la vista Cocina. |
| Flujos alternos | **A1. Platillo no disponible** (paso 2 o 3): `available = false`. `cotizar_pedido` regresa el error "… no está disponible por ahora" y el agente sugiere algo parecido del menú (`<<extend>>` Sugerir alternativa). Regresa al paso 3.<br>**A2. El menú cambió antes de confirmar** (paso 6): la cocina apagó un platillo entre la cotización y el "sí". `crear_pedido` lo vuelve a validar, falla con el mismo error y **no se crea nada**. El agente avisa y propone cambiarlo. Regresa al paso 3.<br>**A3. Platillo que no existe** (paso 2): el cliente pide algo que no está en el menú ("una pizza"). El agente dice que no lo hay y ofrece lo que sí hay.<br>**A4. Recomendación** (paso 1): el cliente da tiempo o presupuesto ("tengo 10 min y 80 pesos"). El agente recomienda opciones que quepan (`<<extend>>` Recomendar).<br>**A5. El cliente no confirma** (paso 5): cambia el pedido (regresa al paso 3) o lo abandona. No se crea nada.<br>**A6. Fuera de tema**: el cliente pregunta otra cosa. El agente regresa amablemente al tema de la cafetería.<br>**A7. Falla un servicio**: si la API de Anthropic o la base no responden, `POST /chat` responde 502 con un mensaje para reintentar. No se crea nada.<br>**A8. Conversación muy larga**: más de 40 mensajes. `POST /chat` responde 400 y pide empezar una nueva. |
| Postcondiciones | **Éxito:** existe una fila nueva en `orders` con `status = 'pendiente'`, el total calculado por el backend y el nombre del cliente. La ve la vista Cocina.<br>**Fallo:** no se creó ninguna fila. |
| Endpoint / módulo | `POST /chat` → `agente.responder` → tools `listar_menu`, `cotizar_pedido`, `crear_pedido` → `services/menu.py`, `services/pedidos.py` → tablas `items` y `orders` |

### CU-02 — Pedir con el menú y el carrito de la app

| Campo | Detalle |
|---|---|
| Actor principal | Alumno/cliente |
| Precondiciones | 1. La app de Lovable está publicada y Lovable Cloud responde.<br>2. Hay platillos disponibles en `items`. |
| Disparador | El cliente entra a la vista Cliente y ve el "Menú del día". |
| Flujo principal | 1. La app lee `items` y muestra los platillos agrupados en Platos y Bebidas, con su precio en MXN.<br>2. El cliente usa los botones "Agregar" y "Quitar" de cada platillo para elegir cantidades.<br>3. La sección "Tu pedido" muestra el carrito y el total al momento.<br>4. El cliente presiona "Confirmar pedido".<br>5. La app registra la fila en `orders` con `status = 'pendiente'`. El carrito no pide nombre, así que `customer_name` puede quedar vacío (`null`); en la vista Cocina el pedido se identifica por su número.<br>6. La app muestra el ticket del pedido (continúa en CU-03). El cliente paga en caja al recoger. |
| Flujos alternos | **A1. Carrito vacío** (paso 4): no hay nada que confirmar ("Tu pedido está vacío").<br>**A2. El menú cambió antes de confirmar** (paso 4): la cocina apagó un platillo que estaba en el carrito. Ese platillo ya no está disponible y el cliente lo debe quitar o cambiar antes de confirmar. A diferencia del chat (CU-01 A2), esta validación depende de la app de Lovable, no de nuestro backend.<br>**A3. Falla la conexión con Lovable Cloud** (paso 1 o 5): el menú no carga ("Cargando menú…") o el pedido no se guarda. El cliente reintenta. |
| Postcondiciones | **Éxito:** fila nueva en `orders` con `status = 'pendiente'`, visible en la vista Cocina.<br>**Fallo:** no se creó ninguna fila. |
| Endpoint / módulo | App de Lovable (vista Cliente) → Lovable Cloud (PostgREST) → tablas `items` y `orders`. No pasa por nuestra API. |

### CU-03 — Consultar el estado del ticket

| Campo | Detalle |
|---|---|
| Actor principal | Alumno/cliente |
| Actores secundarios | Agente IA (solo en el flujo alterno por chat) |
| Precondiciones | El cliente hizo un pedido (CU-01 o CU-02) y conoce su número. |
| Disparador | El cliente quiere saber si ya puede recoger su pedido. |
| Flujo principal | 1. Después de confirmar, la app muestra el ticket con el número de pedido, los platillos, el total y el estado.<br>2. El ticket se actualiza solo cuando la cocina cambia el estado en `orders`.<br>3. El cliente ve `pendiente` (en cocina), `lista` (ya puede recoger) o `cancelada`.<br>4. Cuando dice `lista`, el cliente pasa a recoger y paga en caja. |
| Flujos alternos | **A1. Por chat** (`<<extend>>`): el cliente pregunta "¿cómo va mi pedido 9?". El agente llama a `obtener_pedido` y responde con el estado.<br>**A2. Pedido inexistente**: el número no existe en `orders`. Por chat, `obtener_pedido` falla y el agente le dice que no encontró ese pedido y le pide revisar el número. Por API, `GET /pedidos/{id}` responde 404.<br>**A3. Pedido cancelado**: el estado es `cancelada` (p. ej. se acabó un ingrediente). El cliente puede hacer un pedido nuevo. |
| Postcondiciones | El cliente conoce el estado real de su pedido. No cambia nada en la base. |
| Endpoint / módulo | Ticket de la app (lee `orders`) · `POST /chat` → tool `obtener_pedido` · `GET /pedidos/{pedido_id}` → `pedidos.obtener_pedido` |

### CU-04 — Cocina marca el pedido como lista o cancelada y apaga platillos

| Campo | Detalle |
|---|---|
| Actor principal | Personal de cocina |
| Precondiciones | 1. El personal conoce la contraseña de la vista Cocina.<br>2. Para marcar pedidos: hay pedidos con `status = 'pendiente'`. |
| Disparador | Llega un pedido nuevo o se acaba un platillo. |
| Flujo principal | 1. El personal abre la vista Cocina y escribe la contraseña ("Acceso a cocina").<br>2. La app muestra los pedidos pendientes con nombre del cliente, platillos, cantidades y total, sin importar si llegaron por chat o por carrito.<br>3. El personal prepara el pedido y lo marca como `lista`.<br>4. La app actualiza `orders.status` y el ticket del cliente cambia solo (CU-03).<br>5. Si se acaba un platillo, el personal lo apaga y la app pone `items.available = false`. Desde ese momento el carrito y el agente ya no lo ofrecen. |
| Flujos alternos | **A1. Contraseña incorrecta** (paso 1): no entra a la vista Cocina.<br>**A2. Cancelar** (paso 3): no se puede preparar el pedido. El personal lo marca como `cancelada` y el cliente lo ve en su ticket.<br>**A3. Volver a prender un platillo** (paso 5): cuando hay otra vez, el personal lo prende (`available = true`) y vuelve a aparecer en el menú y en las respuestas del agente.<br>**A4. Platillo apagado con pedidos en curso**: los pedidos ya creados no cambian. Solo afecta a los nuevos (ver CU-01 A2 y CU-02 A2). |
| Postcondiciones | `orders.status` es `lista` o `cancelada`, y/o `items.available` refleja lo que hay en cocina. CU-01, CU-02 y CU-03 leen ese cambio. |
| Endpoint / módulo | App de Lovable (vista Cocina) → Lovable Cloud → tablas `orders` e `items`. No pasa por nuestra API. |

## Priorización
<!-- Por qué estos sobre otros (valor para el usuario vs esfuerzo, como en Semana 7) -->
