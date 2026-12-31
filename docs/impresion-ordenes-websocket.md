# Impresión de órdenes por WebSocket

Este documento describe el contrato actual entre el backend, el frontend y la aplicación de escritorio que mantiene conectada la impresora de un local.

## 1. Componentes

- **Backend FastAPI:** crea la orden, prepara el ticket, lo envía al local y actualiza el estado de impresión.
- **Frontend:** crea y consulta órdenes mediante HTTP. No imprime directamente.
- **Aplicación de escritorio del local:** abre el WebSocket, recibe los trabajos de impresión, los envía a la impresora y confirma el resultado.
- **Impresora:** es controlada por la aplicación de escritorio; el backend no se comunica directamente con el hardware.

El flujo se identifica con:

- `id_local`: identifica el local al que pertenece la impresora.
- `job_id`: identifica el trabajo de impresión y coincide con el `id` de la orden convertido a texto.

## 2. Flujo general

```mermaid
sequenceDiagram
    participant F as Frontend
    participant B as Backend
    participant A as App escritorio
    participant P as Impresora
    participant DB as Base de datos

    F->>B: POST /orden/
    B->>DB: Inserta la orden
    B-->>F: Respuesta HTTP con la orden creada
    B->>B: Resuelve id_local mediante la mesa
    B->>A: print_job por WebSocket
    A->>P: Imprime el ticket
    A->>B: print_ack SUCCESS o FALLO
    B->>DB: Actualiza estado_impresion
```

La respuesta HTTP de creación no espera a que termine la impresión. El despacho se agenda como tarea en segundo plano.

### Comprobar la conexión del local

El backend expone un endpoint para comprobar si la aplicación de escritorio está conectada al WebSocket:

```http
GET /printer/status/<id_local>
```

Este endpoint requiere `Authorization: Bearer <access_token>` de un usuario activo
con permiso de lectura de órdenes. El estado se consulta dentro de la empresa
asociada al token.

Ejemplo:

```http
GET /printer/status/7
```

Respuesta cuando existe una conexión:

```json
{
  "id_local": "7",
  "connected": true,
  "active_connections": 1,
  "message": "Aplicación de impresión conectada",
  "limitation": "Este endpoint confirma la conexión WebSocket con el backend, pero no verifica que la impresora física esté encendida o disponible."
}
```

Respuesta cuando no existe:

```json
{
  "id_local": "7",
  "connected": false,
  "active_connections": 0,
  "message": "No hay aplicación de impresión conectada"
}
```

Este endpoint es útil para diagnosticar antes de crear una orden. `connected: true` solo demuestra que la aplicación de escritorio mantiene el socket abierto; no demuestra que haya una impresora instalada, encendida o lista. La confirmación real de un trabajo ocurre únicamente cuando el backend recibe `print_ack`.

Los endpoints `/printer/status` y `/printer/pending` requieren un access token
con permiso de lectura de órdenes. `/printer/pending/.../retry` requiere permiso
de edición de órdenes. El backend usa el tenant del token y no acepta un tenant
indicado en la ruta o el cuerpo.

### Recuperar órdenes pendientes

Para consultar las órdenes que todavía tienen `estado_impresion = "PENDIENTE"` y pertenecen al local:

```http
GET /printer/pending/<id_local>
```

La respuesta incluye la orden completa, sus relaciones disponibles y un `print_job` listo para que la aplicación lo procese:

```json
{
  "id_local": "7",
  "count": 1,
  "orders": [
    {
      "id": 42,
      "estado_impresion": "PENDIENTE",
      "print_job": {
        "event": "print_job",
        "job_id": "42",
        "orden_id": 42,
        "cantidad": 2,
        "observacion": "Sin cebolla",
        "estado": 1,
        "mesa": {"id": 7, "nombre": "Mesa 7"},
        "producto": {"id": 15, "nombre": "Hamburguesa", "descripcion": "Carne, queso y pan"},
        "detalle_producto": {"cod_barra": "2000000001", "color": "Rojo"},
        "precio": {"id": 3, "monto": 25000},
        "fecha_creado": "2026-08-20T14:25:00+00:00"
      }
    }
  ]
}
```

Para reenviar una orden pendiente:

```http
POST /printer/pending/<id_local>/<order_id>/retry
```

Ejemplo:

```http
POST /printer/pending/7/42/retry
```

Si la orden no pertenece al local o ya no está pendiente, la respuesta indica `sent: false` y `Orden pendiente no encontrada para este local`. Si el local no tiene una conexión activa, el despacho se marca como `FALLO` con `last_print_error = "Local sin conexión activa"`.

La aplicación de escritorio también puede solicitar la lista por el WebSocket enviando:

```json
{
  "event": "get_pending_prints"
}
```

El backend responde con `event: "pending_prints"` y contiene los `print_job` pendientes. La consulta recupera como máximo 100 órdenes. Después de imprimir cada trabajo, la aplicación debe enviar el `print_ack` habitual. El estado no se actualiza a `IMPRESO` por listar o reenviar la orden, sino únicamente al recibir el ACK `SUCCESS`.

## 3. API HTTP para el frontend

### Crear una orden

```http
POST /orden/
Authorization: Bearer <token>
Content-Type: application/json
```

Ejemplo de solicitud:

```json
{
  "estado": 1,
  "cantidad": 2,
  "observacion": "Sin cebolla",
  "id_mesafk": 7,
  "id_detalleproductofk": "2000000001",
  "id_usuariofk": 12,
  "id_preciofk": 3
}
```

Campos relevantes para impresión:

| Campo | Tipo | Uso |
|---|---|---|
| `id_mesafk` | `integer` | Permite localizar el local mediante la mesa. Es necesario para enrutar el trabajo. |
| `cantidad` | `integer` | Cantidad que se muestra en el ticket. |
| `observacion` | `string` o `null` | Nota que se muestra en el ticket. |
| `id_detalleproductofk` | `string` | Identifica el detalle del producto. Se usa para obtener nombre, descripción, código de barras y color. |
| `id_preciofk` | `integer` | Permite obtener el precio asociado. |

La respuesta tiene el formato general:

```json
{
  "message": {
    "id": 42,
    "id_mesafk": 7,
    "cantidad": 2,
    "estado_impresion": "PENDIENTE",
    "last_print_error": null
  }
}
```

La forma exacta de la orden devuelta depende de los campos persistidos por la base de datos. El frontend debe consultar la orden para conocer el estado final de impresión.

### Consultar órdenes

```http
GET /orden/?id=42
Authorization: Bearer <token>
```

También se pueden usar `estado`, `id_mesafk`, `id_detalleproductofk`, `limit` y `offset`.

Para una orden concreta, la respuesta es similar a:

```json
{
  "message": {
    "id": 42,
    "estado_impresion": "IMPRESO",
    "IMPRESO_at": "2026-08-20T14:30:00+00:00",
    "last_print_error": null
  }
}
```

### Estados de impresión

| Estado | Significado |
|---|---|
| `PENDIENTE` | El backend encontró una conexión activa y envió el trabajo. Todavía espera el ACK. |
| `IMPRESO` | La aplicación de escritorio respondió con `SUCCESS`. |
| `FALLO` | No se encontró el local, el local estaba desconectado, ocurrió un error de despacho o la aplicación respondió con `FALLO`. |

Actualmente no existe un contador persistido de intentos ni un reintento automático después de un fallo. La recuperación se realiza mediante el endpoint de pendientes o solicitando los pendientes por WebSocket.

## 4. WebSocket de la aplicación de escritorio

### Conexión

```text
ws://<host>:<puerto>/ws/printer/<id_local>
```

El handshake WebSocket requiere la cabecera
`Authorization: Bearer <access_token>` de un usuario activo con permiso de lectura
de órdenes. La app de escritorio debe mantener el token fuera de la URL; los
sockets se agrupan por empresa y local para no cruzar trabajos entre tenants.

En producción debe usarse `wss://` cuando el backend esté detrás de TLS:

```text
wss://api.example.com/ws/printer/7
```

La conexión se acepta y registra bajo la combinación tenant + `id_local`. La
aplicación de escritorio debe proteger el access token y conectarse únicamente
con el `id_local` asignado al equipo.

La aplicación debe mantener una sola conexión activa por equipo de impresión. Si hay varias conexiones para el mismo local, el backend envía el mismo `print_job` a todas ellas; eso puede producir impresiones duplicadas.

### Mensaje recibido: `print_job`

El backend envía un objeto JSON con este formato:

```json
{
  "event": "print_job",
  "job_id": "42",
  "orden_id": 42,
  "cantidad": 2,
  "observacion": "Sin cebolla",
  "estado": 1,
  "mesa": {
    "id": 7,
    "nombre": "Mesa 7",
    "id_local": 1
  },
  "producto": {
    "id": 15,
    "nombre": "Hamburguesa",
    "descripcion": "Carne, queso y pan"
  },
  "detalle_producto": {
    "cod_barra": "2000000001",
    "color": "Rojo"
  },
  "precio": {
    "id": 3,
    "monto": 25000
  },
  "fecha_creado": "2026-08-20T14:25:00+00:00"
}
```

Notas sobre el payload:

- `job_id` debe usarse como identificador de impresión y enviarse sin modificar en el ACK.
- `orden_id` es el mismo identificador, pero conserva el tipo original de la orden.
- Algunos valores relacionados pueden ser `null` si no existe la relación correspondiente.
- `producto`, `mesa`, `detalle_producto` y `precio` son objetos para facilitar el renderizado del ticket.
- El backend envía el trabajo a todas las conexiones activas del `id_local`, no selecciona una impresora concreta.

### Mensaje enviado: `print_ack`

Después de terminar el trabajo, la aplicación de escritorio debe responder por la misma conexión:

```json
{
  "event": "print_ack",
  "job_id": "42",
  "status": "SUCCESS",
  "error_message": null
}
```

Para un fallo:

```json
{
  "event": "print_ack",
  "job_id": "42",
  "status": "FALLO",
  "error_message": "La impresora no responde"
}
```

Contrato del ACK:

| Campo | Valores | Requerido |
|---|---|---|
| `event` | `print_ack` | Sí |
| `job_id` | Identificador de la orden como texto | Sí |
| `status` | `SUCCESS` o `FALLO` | Sí |
| `error_message` | Texto del error o `null` | No |

El backend valida el evento, `job_id` y `status`. Un JSON inválido, un evento diferente o un ACK que no cumpla el esquema se ignora y se registra en logs; no se envía una respuesta de error por WebSocket.

## 5. Comportamiento de la aplicación de escritorio

La aplicación debe:

1. Leer de su configuración la URL del backend y el `id_local` asignado.
2. Conectarse a `/ws/printer/{id_local}` al iniciar.
3. Mostrar o registrar el estado de conexión.
4. Escuchar mensajes JSON continuamente.
5. Procesar únicamente mensajes cuyo `event` sea `print_job`.
6. Imprimir usando los datos recibidos.
7. Enviar `SUCCESS` únicamente cuando la impresora confirme que terminó el trabajo.
8. Enviar `FALLO` con `error_message` cuando no pueda imprimir.
9. Reconectarse con espera incremental si el socket se cierra o falla la red.
10. Evitar procesar dos veces el mismo `job_id` en caso de reconexión o reenvío.

La aplicación no debe enviar `SUCCESS` al recibir el mensaje: recibir el trabajo significa que fue entregado al equipo, no que la impresora lo imprimió.

## 6. Casos de error y recuperación

### Local desconectado antes del despacho

Si no existe una conexión activa para el `id_local`, el backend no puede enviar el trabajo y actualiza:

```json
{
  "estado_impresion": "FALLO",
  "last_print_error": "Local sin conexión activa"
}
```

La orden no queda en una cola persistente para reintento posterior. El frontend puede ofrecer una acción explícita de reimpresión cuando el equipo vuelva a estar conectado.

### Orden sin mesa o local

Si no se puede resolver `id_local` desde `id_mesafk`, el backend actualiza la orden como `FALLO` con:

```text
La orden no tiene un local asociado (mesa sin local)
```

### Error de impresora

La aplicación debe enviar `FALLO` y un mensaje útil. El backend guarda ese mensaje en `last_print_error` y deja `IMPRESO_at` en `null`.

### Desconexión durante el envío

El backend elimina la conexión que falló. Si otra conexión del mismo local recibe correctamente el mensaje, el envío se considera realizado y la orden queda `PENDIENTE` hasta recibir un ACK.

## 7. Recomendaciones para el frontend

- Después de crear una orden, mostrar `PENDIENTE` como "Enviando" o "Pendiente de impresión", no como impresa.
- Consultar la orden o refrescar su estado para distinguir `PENDIENTE`, `IMPRESO` y `FALLO`.
- Mostrar `last_print_error` cuando el estado sea `FALLO`.
- No asumir que una respuesta HTTP exitosa implica impresión exitosa.
- Usar `job_id`/`id` para permitir reimpresión y evitar confundir órdenes.
- Considerar una acción de reintento explícita, porque el backend no reintenta automáticamente.

## 8. Recomendaciones de seguridad y operación

El endpoint WebSocket actual no valida un token ni autoriza que el cliente pueda usar el `id_local` indicado. Antes de exponerlo en una red no confiable, conviene añadir autenticación específica para la aplicación de escritorio, por ejemplo un token por local o por dispositivo, además de validar que el token corresponda al `id_local` de la URL.

También conviene definir una política de entrega para múltiples dispositivos por local. Con el comportamiento actual, cada conexión activa recibe una copia del mismo trabajo; si solo debe imprimir una máquina, debe mantenerse una conexión única o cambiar el backend para seleccionar un consumidor.

## 9. Resumen del contrato mínimo

```text
Conectar:  ws(s)://<backend>/ws/printer/<id_local>
Recibir:   { event: "print_job", job_id: string, ... }
Responder: { event: "print_ack", job_id: string,
             status: "SUCCESS" | "FALLO", error_message: string | null }
Estados:   PENDIENTE -> IMPRESO
           PENDIENTE -> FALLO
```
