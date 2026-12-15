# Frontend

La app web de la cafetería está hecha en **Lovable** y su código vive en Lovable, no en esta carpeta.

- **App publicada:** https://cafecito-order-flow.lovable.app
- **Vista Cliente:** menú, carrito, "Confirmar pedido", ticket que se actualiza solo y el botón del asistente (chat con el bot).
- **Vista Cocina** (con contraseña): pedidos pendientes, marcar `lista` o `cancelada` y apagar platillos.

## Cómo se conecta con este repo

- El **carrito y la Cocina** leen y escriben directo en Lovable Cloud (Supabase), en las tablas `items` y `orders`.
- El **chat** manda el historial a `POST /chat` de nuestra API en Render (https://itam-bot-api.onrender.com). La URL está en `src/config.ts` de la app.
- Cuando la respuesta trae `pedido`, la app lo muestra como el ticket actual, igual que un pedido hecho con el carrito.

Ver la arquitectura completa en [docs/02-arquitectura.md](../docs/02-arquitectura.md).
