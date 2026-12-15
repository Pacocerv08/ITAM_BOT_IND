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

Usa una tabla por caso. Prioriza los que sí implementamos y marca cuáles quedan como futuros.

### CU-01 — Armar y confirmar un pedido con el agente

| Campo | Detalle |
|---|---|
| Actor principal | |
| Precondiciones | |
| Disparador | |
| Flujo principal | 1. … |
| Flujos alternos | |
| Postcondiciones | |
| Endpoint / módulo | `POST /chat` → `agente.responder` → `pedidos.crear_pedido` |

### CU-02 — Consultar el menú
### CU-03 — Dar seguimiento al estado del pedido
### CU-04 — Cocina avanza el estado del pedido

## Priorización
<!-- Por qué estos sobre otros (valor para el usuario vs esfuerzo, como en Semana 7) -->
