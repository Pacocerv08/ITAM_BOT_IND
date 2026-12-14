# Arquitectura — 10 pts

> Dueño: @davidlem548-jpg · Rama: `docs/arquitectura` · Revisa: @Pacocerv08

## Prototipo (lo que entregamos)
<!-- Monolito modular en capas (Semana 4-5): Presentación (frontend) → API (routers) → Negocio (services) → Datos (menu.json / memoria) + servicio externo Anthropic API -->

## Arquitectura objetivo (producción)
<!-- Microservicios + eventos (la que hicimos en noviembre): Bot/API Gateway, Menú, Pedidos, Pagos, Usuarios, Notificaciones, Cocina; bus de eventos (PedidoConfirmado, PedidoListo...) -->

## Diagrama
<!-- Mermaid (GitHub lo renderiza):
```mermaid
flowchart LR
  U[Alumno] --> F[Frontend web] --> API[FastAPI]
  API --> S1[Servicio Menú]
  API --> S2[Servicio Pedidos]
  API --> AG[Agente] --> C[(Anthropic API)]
```
-->

## Decisiones y por qué
<!-- Por qué capas en el prototipo, por qué migrar a microservicios+eventos al escalar, por qué Haiku (costo/latencia) -->

## Requerimientos no funcionales y seguridad
<!-- Semana 10: API key en secretos, TLS, validación de inputs, límite de tokens/rate limit, prompt injection -->
