# Costos de la aplicación — 20 pts

> Dueño: @davidlem548-jpg · Rama: `docs/costos` · Depende de: `06-usuarios-por-mes.md`

Todos los montos de desarrollo están en **pesos mexicanos (MXN)**. Los servicios que se cobran en dólares (Anthropic, Lovable y Render) se convierten con el **tipo de cambio FIX de Banxico del 14/12/2026: 19.8735 MXN por USD** (https://www.banxico.org.mx/tipcamb/main.do).

## 1. Costo de desarrollo (Plantilla de costos de la clase)

Reglas de la plantilla (Semanas 8-9):
- Estimado real = estimado × **1.75** (PM, Diseño) o × **1.3** (Dev, Senior Dev)
- Días reales al mes = 20 × 0.75 = **15** → salario diario = salario / 15
- Costo por rol = días reales × % de dedicación × salario diario
- Costo operativo: (operativo / 20) × días, prorrateado al **10 %**
- IVA **16 %** aparte

### Corregimos 2 errores de la plantilla

La plantilla original de la clase trae dos fórmulas mal referenciadas. Usamos la versión corregida:

1. **G4 (costo de Senior Dev) jalaba `N7` en lugar de `N3`.** Tomaba el salario de otra fila, así que el costo del Senior Dev salía con un salario que no era el suyo. Ahora apunta a `N3`, su salario diario.
2. **D7 (total de días) se saltaba la fila de Desarrollo.** La suma no incluía al Dev, que es el rol con más días, y el total salía mucho más bajo. Ahora D7 suma las 4 filas de roles.

### Salarios (fuente: Indeed México, diciembre de 2026)

Usamos el promedio nacional de sueldos publicados en Indeed México para que los 4 roles salgan de la misma fuente y la misma fecha.

| Rol | Puesto en Indeed | Salario mensual | Salario diario (÷ 15) | Buffer | % de dedicación | Fuente |
|---|---|---|---|---|---|---|
| PM | Product manager | $18,981 | $1,265.40 | 1.75 | 50 % | https://mx.indeed.com/career/product-manager/salaries (217 sueldos, act. 27/11/2026) |
| Diseño | Diseñador/a UX | $18,596 | $1,239.73 | 1.75 | 100 % | https://mx.indeed.com/career/diseñador-ux/salaries (58 sueldos, act. 05/12/2026) |
| Dev | Desarrollador/a de software | $16,782 | $1,118.80 | 1.3 | 100 % | https://mx.indeed.com/career/developer/salaries (3.1k sueldos, act. 07/12/2026) |
| Senior Dev | Desarrollador/a senior | $21,942 | $1,462.80 | 1.3 | 75 % | https://mx.indeed.com/career/senior-developer/salaries (71 sueldos, act. 04/12/2026) |

El % de dedicación refleja cómo trabajamos: el PM reparte su tiempo con otras tareas (50 %), Diseño y Dev están de lleno en el proyecto (100 %) y el Senior Dev divide su tiempo entre revisar PRs y construir el agente (75 %).

### Estimación por funcionalidad

Los días estimados son días ideales de trabajo de una persona. "Estimado real" = estimado × buffer del rol; "Días con %" = estimado real × % de dedicación; "Costo" = días con % × salario diario.

| Funcionalidad | Rol | Estimado (días) | Estimado real | % | Días con % | Costo |
|---|---|---|---|---|---|---|
| App web (Lovable) | PM | 2 | 3.50 | 50 % | 1.75 | $2,214.45 |
| App web (Lovable) | Diseño | 4 | 7.00 | 100 % | 7.00 | $8,678.13 |
| App web (Lovable) | Dev | 5 | 6.50 | 100 % | 6.50 | $7,272.20 |
| App web (Lovable) | Senior Dev | 1 | 1.30 | 75 % | 0.975 | $1,426.23 |
| Integración con base de datos | PM | 1 | 1.75 | 50 % | 0.875 | $1,107.22 |
| Integración con base de datos | Dev | 3 | 3.90 | 100 % | 3.90 | $4,363.32 |
| Integración con base de datos | Senior Dev | 2 | 2.60 | 75 % | 1.95 | $2,852.46 |
| Agente IA | PM | 2 | 3.50 | 50 % | 1.75 | $2,214.45 |
| Agente IA | Diseño | 1 | 1.75 | 100 % | 1.75 | $2,169.53 |
| Agente IA | Dev | 4 | 5.20 | 100 % | 5.20 | $5,817.76 |
| Agente IA | Senior Dev | 5 | 6.50 | 75 % | 4.875 | $7,131.15 |
| API/Chat | PM | 1 | 1.75 | 50 % | 0.875 | $1,107.22 |
| API/Chat | Diseño | 1 | 1.75 | 100 % | 1.75 | $2,169.53 |
| API/Chat | Dev | 3 | 3.90 | 100 % | 3.90 | $4,363.32 |
| API/Chat | Senior Dev | 2 | 2.60 | 75 % | 1.95 | $2,852.46 |
| Deploy | PM | 0.5 | 0.875 | 50 % | 0.4375 | $553.61 |
| Deploy | Dev | 1 | 1.30 | 100 % | 1.30 | $1,454.44 |
| Deploy | Senior Dev | 1 | 1.30 | 75 % | 0.975 | $1,426.23 |
| CI/Pruebas | PM | 0.5 | 0.875 | 50 % | 0.4375 | $553.61 |
| CI/Pruebas | Dev | 3 | 3.90 | 100 % | 3.90 | $4,363.32 |
| CI/Pruebas | Senior Dev | 1 | 1.30 | 75 % | 0.975 | $1,426.23 |

Los costos de cada fila están redondeados al centavo; los totales se calculan sin redondear, por eso pueden diferir por 1-3 centavos de sumar la columna.

Diseño no participa en Integración con base de datos, Deploy ni CI/Pruebas, por eso esas filas no aparecen (0 días).

### Totales por rol

| Rol | Días reales (con buffer) | Costo |
|---|---|---|
| PM | 12.25 | $7,750.58 |
| Diseño | 10.50 | $13,017.20 |
| Dev | 24.70 | $27,634.36 |
| Senior Dev | 15.60 | $17,114.76 |
| **Total de roles (incluye la fila de Dev)** | **63.05** | **$65,516.90** |

### Costo operativo

| Concepto | Monto mensual | Supuesto |
|---|---|---|
| Lugar de trabajo (coworking, 4 lugares) | $12,000 | Estimado del equipo |
| Equipo (depreciación de 4 laptops) | $4,000 | Estimado del equipo |
| Internet y luz | $2,000 | Estimado del equipo |
| Licencias y herramientas (Lovable Pro y otras) | $2,000 | Lovable Pro: $25 USD ≈ $497 MXN; ver sección 3 |
| **Operativo mensual** | **$20,000** | |

Días del proyecto = **fila D7 corregida**: la suma de los días reales de los 4 roles = 12.25 + 10.50 + 24.70 + 15.60 = **63.05 días**.

Costo operativo = ($20,000 / 20) × 63.05 días × 10 % = **$6,305.00**

### Total de desarrollo

| Concepto | Costo |
|---|---|
| Roles | $65,516.90 |
| Operativo prorrateado (10 %) | $6,305.00 |
| **Subtotal** | **$71,821.90** |
| IVA (16 %) | $11,491.50 |
| **Total de desarrollo con IVA** | **$83,313.40** |

## 2. Costo de IA (obligatorio, porque usamos Anthropic)

El agente usa **`claude-sonnet-5-5`** (variable `ANTHROPIC_MODEL` en Render y default en `backend/app/services/agente.py`).

### Fórmula

```
costo IA al mes = (tokens de entrada por mensaje × precio de entrada
                 + tokens de salida por mensaje × precio de salida) / 1,000,000
                 × mensajes por conversación
                 × conversaciones al mes
```

Mensajes por conversación y conversaciones al mes salen de [06-usuarios-por-mes.md](06-usuarios-por-mes.md). Un "mensaje" es un mensaje del usuario, o sea una llamada a `POST /chat`.

### Precio del modelo

Fuente: página oficial de precios de Anthropic, https://platform.claude.com/docs/en/about-claude/pricing, consultada el **14/12/2026**. Precios en USD por millón de tokens (MTok).

| Modelo | Entrada | Salida | Lectura de caché |
|---|---|---|---|
| **Claude Sonnet 5.5** (`claude-sonnet-5-5`, el que usamos) | $2.00 | $10.00 | $0.10 |
| Claude Haiku 5.5 (`claude-haiku-5-5`, comparación; prompts de hasta 100k tokens) | $0.10 | $0.50 | $0.01 |

### Tokens por mensaje

Cada mensaje del usuario dispara en promedio **2 llamadas** a la API de Anthropic: en la primera el modelo pide una tool (`listar_menu`, `cotizar_pedido` o `crear_pedido`) y en la segunda contesta con el resultado. Cada llamada reenvía el prompt del sistema, la definición de las tools y el historial.

| Parte de cada llamada | Tokens aprox. | De dónde sale |
|---|---|---|
| `SYSTEM_PROMPT` de `agente.py` | 300 | 883 caracteres de texto en español |
| Definición de las 4 tools (`TOOLS`) | 500 | 1,437 caracteres de JSON |
| Prompt de sistema que agrega Anthropic al usar tools | 286 | Tabla "Tool use pricing" de la página de precios (Sonnet 5.5, `tool_choice` auto) |
| Historial promedio (mensajes + resultado de `listar_menu` con 7 platillos) | 650 | Estimado; crece con la conversación |
| **Entrada por llamada** | **≈ 1,750** | |

- **Entrada por mensaje** ≈ 2 llamadas × 1,750 = **3,500 tokens**
- **Salida por mensaje** ≈ 2 llamadas × 200 = **400 tokens** (respuesta corta en español, el bloque `tool_use` y el razonamiento adaptativo que Sonnet 5.5 hace por default; se cobra como salida)
- **Costo por mensaje (Sonnet 5.5)** = (3,500 × $2 + 400 × $10) / 1,000,000 = **$0.011 USD**
- **Costo por conversación** = $0.011 × 4 mensajes = **$0.044 USD**

### Costo mensual por escenario

| Escenario | Conversaciones/mes | Mensajes/conversación | Costo/mes Sonnet 5.5 (USD) | Costo/mes Sonnet 5.5 (MXN) | Costo/mes Haiku 5.5 (USD) |
|---|---|---|---|---|---|
| Pesimista | 1,338 | 4 | $58.87 | $1,169.95 | $2.94 |
| **Base** | **4,680** | **4** | **$205.92** | **$4,092.35** | $10.30 |
| Optimista | 11,145 | 4 | $490.38 | $9,745.57 | $24.52 |

En el escenario base hay 3,744 pedidos por chat al mes, así que **la IA cuesta unos $0.055 USD (≈ $1.09 MXN) por pedido hecho por chat**, contra un ticket típico de $85 MXN (torta de milanesa + café).

### Comparación con Haiku: por qué Sonnet

Haiku 5.5 es **20 veces más barato** ($10.30 contra $205.92 USD al mes en el escenario base). Aun así elegimos Sonnet 5.5:

- **El error cuesta más que el token.** Si el agente entiende mal un pedido ("dos cafés" contra "un café para dos"), la cocina prepara comida que nadie recoge y el usuario deja de confiar en el chat. La diferencia entre los dos modelos es de $195.62 USD al mes (≈ $3,888 MXN), unos $194 MXN por día hábil: lo mismo que 2.3 pedidos de $85 mal hechos al día. Con 187 pedidos por chat al día en el escenario base, basta con que Haiku se equivoque en un 1.2 % más de pedidos que Sonnet para que el ahorro desaparezca.
- **El tool use es el centro del producto.** El agente tiene que encadenar `listar_menu` → `cotizar_pedido` → confirmar → `crear_pedido` sin saltarse la confirmación ni inventar ids. Ahí es donde un modelo más capaz rinde más.
- **El costo por pedido sigue siendo bajo** (≈ $1.09 MXN) y está acotado por los controles de abajo.
- **Cambiar de modelo no requiere código.** Se cambia `ANTHROPIC_MODEL` en Render. Si las métricas de *task success* de [06-usuarios-por-mes.md](06-usuarios-por-mes.md) muestran que Haiku resuelve igual de bien, se migra en un deploy.

### Control de gasto

- **Tope mensual en Anthropic.** La API key vive en un **workspace propio de Anthropic con tope de gasto mensual**. Si se llega al tope, la API deja de responder (el chat regresa 502) pero no se generan cargos de más. La recomendación es fijarlo arriba del escenario optimista (≈ $500 USD) y ajustarlo con el gasto real.
- **Topes en el código** que acotan el peor caso de cada mensaje: máximo **40 mensajes** por conversación (`routers/chat.py`), **1,024 tokens** de salida por respuesta y **5 vueltas** de tool use por mensaje (`agente.py`). En el peor caso, un mensaje cuesta unos **$0.11 USD** (5 llamadas × 1,024 tokens de salida y unas 6,000 de entrada cada una), 10 veces el promedio, pero nunca sin límite.
- **La key nunca está en el front.** Solo existe en las variables de entorno de Render, así que nadie puede usarla fuera del chat.

### Optimización propuesta: prompt caching

El prompt del sistema y las tools (~1,100 tokens) son iguales en todas las llamadas. Con *prompt caching* esa parte se cobraría a $0.10 por MTok en lugar de $2 (lectura de caché de Sonnet 5.5), siempre que el prefijo alcance el mínimo cacheable del modelo. El costo por mensaje bajaría de $0.011 a unos **$0.0068 USD (−38 %)**: el escenario base pasaría de $205.92 a unos **$127.67 USD al mes**. No está implementado; es un cambio pequeño en `agente.py` (agregar `cache_control` a la llamada) para después de la entrega.

## 3. Infraestructura mensual

Precios consultados el 14/12/2026, en USD.

| Servicio | Para qué lo usamos | Plan free (prototipo) | Plan de pago (producción) | Fuente |
|---|---|---|---|---|
| **Lovable** | Construir, editar y publicar la app web (vistas Cliente y Cocina). Publicar la app no cuesta | Free: $0, 5 créditos de build al día (tope de 30 al mes) | **Pro: $25/mes** (100 créditos al mes). Lo necesitamos para seguir editando la app sin el tope diario | https://docs.lovable.dev/introduction/subscription-plans · https://docs.lovable.dev/introduction/plans-and-credits |
| **Lovable Cloud** (Supabase) | Base de datos con las tablas `items` y `orders` | Incluido: 20 créditos de Cloud al mes en todos los planes | $0 extra: 2 tablas pequeñas y ~18,000 pedidos al mes en el optimista caben en el crédito incluido. Si se pasa, se descuenta de los créditos generales (≈ $0.25 por crédito en Pro). **Ojo:** si se acaban los créditos, las apps que usan Cloud se pausan | https://docs.lovable.dev/introduction/plans-and-credits |
| **Render** | Hosting de la API en FastAPI con el agente | Free: $0, 512 MB. Se duerme tras **15 min** sin tráfico y tarda **~1 min** en despertar; 750 horas al mes por workspace | **Instancia de 0.5 CPU y 512 MB: $7/mes** (no se duerme) + workspace Hobby $0 | https://render.com/pricing · https://render.com/docs/free |
| **Anthropic** | API del modelo | No hay plan gratis; la compra mínima de créditos es de $5 | Por uso: ver sección 2 | https://platform.claude.com/docs/en/about-claude/pricing |
| **GitHub** | Repo, PRs y CI con GitHub Actions | $0 | $0 (repo público: Actions sin costo) | https://github.com/pricing |
| **Dominio** | — | $0: usamos `cafecito-order-flow.lovable.app` e `itam-bot-api.onrender.com` | $0. Un dominio propio es opcional | — |

**Infra mensual:**

| | Prototipo (hoy) | Producción |
|---|---|---|
| Lovable | $0 | $25.00 |
| Lovable Cloud | $0 | $0 |
| Render | $0 | $7.00 |
| **Total USD** | **$0** | **$32.00** |
| **Total MXN** | **$0** | **$635.95** |

**Por qué pagar Render en producción:** en el plan free la API se duerme a los 15 minutos sin tráfico. El primer alumno que abra el chat después de una clase esperaría cerca de un minuto, justo cuando tiene prisa. Por $7 USD al mes la API siempre está despierta. Para la demo usamos el plan free y abrimos `/health` antes de presentar.

## 4. Resumen

Montos en MXN (FIX 19.8735). El desarrollo se paga una vez; la IA y la infraestructura se pagan cada mes de semestre. Los servicios digitales de proveedores extranjeros también pagan IVA del 16 % en México.

| Concepto | Pesimista | **Base** | Optimista |
|---|---|---|---|
| Desarrollo (único, sin IVA) | $71,821.90 | **$71,821.90** | $71,821.90 |
| IVA del desarrollo (16 %) | $11,491.50 | **$11,491.50** | $11,491.50 |
| **Desarrollo con IVA (único)** | **$83,313.40** | **$83,313.40** | **$83,313.40** |
| IA mensual (Sonnet 5.5) | $1,169.95 | **$4,092.35** | $9,745.57 |
| Infra mensual (producción) | $635.95 | **$635.95** | $635.95 |
| IVA mensual (16 %) | $288.94 | **$756.53** | $1,661.04 |
| **Operación mensual con IVA** | **$2,094.85** | **$5,484.83** | **$12,042.56** |
| Primer año (desarrollo + 10 meses de semestre) | $104,261.90 | **$138,161.70** | $203,739.00 |

Lo que se lleva cada peso al mes en el escenario base: la **IA es el 87 %** de la operación ($4,092.35 de $4,728.30 sin IVA). Por eso las palancas que más importan son las de la sección 2: el tope de gasto, los límites del código y el prompt caching (que bajaría la IA del base a ≈ $2,537 MXN al mes).
