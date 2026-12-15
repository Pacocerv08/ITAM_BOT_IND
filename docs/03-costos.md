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
| **Total (fila D7 corregida, incluye Dev)** | | **$65,516.90** |

### Costo operativo

| Concepto | Monto mensual | Supuesto |
|---|---|---|
| Lugar de trabajo (coworking, 4 lugares) | $12,000 | Estimado del equipo |
| Equipo (depreciación de 4 laptops) | $4,000 | Estimado del equipo |
| Internet y luz | $2,000 | Estimado del equipo |
| Licencias y herramientas (Lovable Pro y otras) | $2,000 | Lovable Pro: $25 USD ≈ $497 MXN; ver sección 3 |
| **Operativo mensual** | **$20,000** | |

Duración del proyecto = la ruta más larga, que es la del Dev: **24.70 días reales**.

Costo operativo = ($20,000 / 20) × 24.70 días × 10 % = **$2,470.00**

### Total de desarrollo

| Concepto | Costo |
|---|---|
| Roles | $65,516.90 |
| Operativo prorrateado (10 %) | $2,470.00 |
| **Subtotal** | **$67,986.90** |
| IVA (16 %) | $10,877.90 |
| **Total de desarrollo con IVA** | **$78,864.80** |

## 2. Costo de IA (obligatorio, porque usamos Anthropic)
<!-- tokens de entrada y salida por conversación × conversaciones/mes (de 06) × precio por millón de tokens del modelo. Pongan la fuente del precio y la fecha -->

## 3. Infraestructura mensual
<!-- hosting de la API y del front, dominio, base de datos -->

## 4. Resumen
| Concepto | Costo |
|---|---|
| Desarrollo (único) | |
| IA mensual | |
| Infra mensual | |
| IVA | |
