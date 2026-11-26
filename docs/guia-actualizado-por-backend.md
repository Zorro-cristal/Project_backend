# Guía: propagar `actualizado_por` en todo el backend

## Objetivo y alcance

El esquema Turso definido en `bdd.sql` requiere `actualizado_por INTEGER NOT NULL`
en las 32 tablas persistentes, con una clave foránea a `usuarios(id)`. Cada alta
debe identificar al usuario que la creó y cada modificación al usuario que hizo
el último cambio.

Esta guía describe cómo propagar ese valor desde el usuario autenticado hasta
cada escritura. No se debe confiar en el valor recibido desde el cliente ni
asignar un usuario ficticio por defecto para ocultar escrituras sin atribución.

## Patrón de referencia: Mesa

En `src/infraestructura/api/mesa_api.py`, POST, PUT y PATCH reciben el usuario
retornado por `permiso_requerido(...)`, leen `current_user["id"]` y asignan
`payload["actualizado_por"]` antes de llamar al servicio. `Mesa` en
`src/infraestructura/models/mesa.py` declara el campo para que el builder lo
conserve.

Al replicar el patrón, hay que preservar la autorización existente. Una ruta
que necesita el usuario en su función puede declarar `current_user` con
`Depends(permiso_requerido(...))` y no duplicar esa dependencia en el decorador.
Para una operación que solo necesita autorización, pero no escribe, puede
mantener la dependencia a nivel de ruta.

## Pasos de implementación

### 1. Mantener el contrato de identidad del usuario

1. Verificar que `get_current_user` devuelve el registro de usuario de la base
   de datos y que `id` corresponde a `usuarios.id`. Actualmente
   `permiso_requerido` devuelve ese registro y las rutas de Mesa usan su campo
   `id`.
2. En cada ruta que escribe, recibir el usuario autenticado mediante la
   dependencia que ya protege esa operación.
3. Validar que el ID existe antes de persistir. Si la identidad no está
   disponible, responder con error explícito; no continuar sin actor.
4. No aceptar `actualizado_por` como un dato de confianza del body, query
   string o cabecera del cliente.

Se recomienda extraer la lectura y validación de `current_user["id"]` a un
helper compartido cuando se aplique a varios routers. El helper debe fallar
explícitamente ante una identidad incompleta y no debe usar IDs de respaldo.

### 2. Asignar el actor en las rutas de escritura

Para cada endpoint POST, PUT y PATCH:

1. Convertir y validar el request con `model_dump()` o
   `model_dump(exclude_unset=True)`, según el comportamiento actual.
2. En actualizaciones, validar que existan campos de negocio que modificar
   **antes** de añadir el campo técnico. Así un PATCH vacío no pasa la
   validación solo porque se agregará `actualizado_por`.
3. Sobrescribir en el servidor `payload["actualizado_por"]` con el ID
   autenticado.
4. Llamar al servicio con el payload completo.

El campo no debe ser editable por el cliente: no agregarlo a los schemas
Pydantic de entrada. Si un cliente envía `actualizado_por`, el valor efectivo
debe seguir siendo el del token, nunca el enviado.

Ejemplo orientativo para un alta:

```python
@router.post("/")
async def crear_producto_api(
    request_body: ProductoRequest,
    current_user: dict = Depends(permiso_requerido('Productos', "crear")),
):
    payload = request_body.model_dump()
    actor_id = current_user.get("id")
    if actor_id is None:
        raise HTTPException(status_code=401, detail="No se pudo determinar el usuario autenticado.")
    payload["actualizado_por"] = actor_id
    return await crear_producto(payload)
```

En PUT/PATCH, comprobar primero que `payload` tenga campos de negocio y recién
después añadir el actor. Si el decorador ya contiene la dependencia de permisos,
evitar declararla dos veces al convertirla en parámetro de la función.

Aplicar también este patrón a rutas de acciones que escriben aunque no parezcan
CRUD:

- Generación y recálculo de cuotas.
- Registro, anulación y recálculo de pagos y saldos.
- Creación de ventas contado/crédito y compras con sus detalles.
- Ajustes de stock y cambios de estado de órdenes.
- Generación o incremento de secuencias de venta.
- Cualquier acción que actualice registros como efecto secundario.

Si una misma operación escribe varias filas o tablas, propagar el mismo actor a
todas las escrituras derivadas: por ejemplo, venta, detalles, cuotas, pagos,
movimientos de stock y secuencia.

### 3. Propagar el actor por servicios y flujos internos

Los endpoints no son la única frontera de escritura. Revisar cada servicio y
flujo que construye o transforma payloads:

1. Añadir `actualizado_por` a los payloads que se reconstruyen campo por campo,
   como payloads normalizados, entidades dataclass y builders que filtran por
   `__annotations__`.
2. Pasar explícitamente el actor a servicios secundarios y subflujos; no
   depender de variables globales, estado de conexión compartido ni datos del
   body original.
3. En las operaciones de ventas/compras que guardan registros hijos, propagar
   el mismo actor a esos hijos aunque se creen desde un servicio distinto.
4. Para servicios invocados fuera de una solicitud HTTP, como procesos
   automáticos o de impresión, definir un actor de sistema dedicado cuyo ID
   exista en `usuarios`, o pasar la identidad autenticada de forma explícita
   cuando el proceso pertenezca a una operación iniciada por una persona.
   No usar silenciosamente el usuario 1 como fallback.

Casos especiales ya visibles en el código:

- `timbrado_service.py` crea/incrementa `secuencias_venta`; sus funciones deben
  aceptar y propagar el actor hasta el `insert` y el incremento.
- `print_service.py` actualiza órdenes desde tareas de impresión y desde ACKs
  recibidos por WebSocket. Esas rutas no tienen necesariamente un usuario HTTP:
  definir y documentar el actor de sistema, o autenticar el cliente de
  impresión y asociar el ACK con la identidad verificada.
- Los flujos bajo `src/shell/flujo/` pueden encadenar la creación de personas,
  clientes, proveedores, usuarios, locales, productos, stock o detalles. Deben
  aceptar el actor como argumento y propagarlo en cada llamada.

### 4. Asegurar la capa común de persistencia

Revisar `src/shell/adapters/database/generic_crud.py`, que centraliza las
escrituras y contiene casos que requieren tratamiento explícito:

- `insert(table, data)`: exigir el actor. Si el ID ya existe, esta función
  puede convertir el alta en una actualización; también en ese caso debe
  registrar al actor que hizo la modificación.
- `update(table, id, updates, key=...)`: asegurar que el actor forme parte del
  `UPDATE` en la misma sentencia.
- `increment(...)`: aceptar el actor y actualizar `actualizado_por` junto con
  el contador en la operación atómica.
- `soft_delete(...)`: recibir y propagar el actor al cambio de estado.
- Toda escritura SQL directa: agregar el actor al `INSERT`/`UPDATE` o canalizar
  la operación por una función común que lo haga.

Conviene validar el campo en esta frontera común y fallar si falta. No se debe
insertar un actor automático para que la operación “pase”: el error debe
identificar la tabla/operación para facilitar la corrección. La validación
central es una defensa adicional y no sustituye la propagación desde la
identidad autenticada.

Las funciones `increment` y `soft_delete`, los `INSERT ... ON CONFLICT` si se
incorporan, y cualquier query SQL especial deben revisarse por separado: no
necesariamente reciben el payload estándar de los repositorios.

### 5. Revisar modelos, schemas y respuestas

1. En entidades/dataclasses usadas para construir escrituras, declarar el
   campo como entero obligatorio cuando corresponda.
2. En request schemas, dejar que el servidor controle el actor; no exponerlo
   como parámetro modificable.
3. Revisar sanitizadores y response models para decidir si el API debe devolver
   `actualizado_por`. Si se devuelve, hacerlo como el ID escalar salvo que
   exista un requisito explícito de expandir la relación.
4. Confirmar que `prepararPayloadDb` no elimina el campo; actualmente conserva
   valores primitivos, pero los builders intermedios deben incluirlo.

### 6. Inventariar todos los módulos de escritura

Revisar los endpoints y servicios de estos módulos, cubriendo sus POST,
PUT, PATCH, anulaciones y acciones de escritura:

`caja`, `categoria`, `cliente`, `compra`, `cuota_compra`, `cuota_venta`,
`detalle_compra`, `detalle_venta`, `detalles_producto`, `egreso`, `ingrediente`,
`local`, `marca`, `mesa`, `orden`, `pago_compra`, `pago_venta`, `permiso`,
`permiso_rol`, `precio`, `producto`, `proveedor`, `reserva`, `rol`, `stock`,
`timbrado`, `usuario`, `vendedor` y `venta`.

Además:

- `auth_api.py`: el login es de lectura, pero cualquier registro/alta real de
  usuarios debe tener actor. Las rutas de ejemplo que no persisten no requieren
  este cambio.
- `persona_api.py`: aunque actualmente sea de lectura, las personas se crean o
  actualizan desde flujos de cliente, proveedor y usuario.
- `printer_api.py` y `print_service.py`: revisar los ACKs WebSocket y tareas de
  impresión que modifican órdenes.
- `timbrado_service.py`: cubrir la creación de secuencias e incrementos usados
  durante ventas.
- Flujos de `compra`, `venta`, `caja`, `proveedor`, `cliente`, `stock`,
  `detalles_producto`, `precio`, `persona` y `usuario` bajo `src/shell/flujo/`.

El inventario de tablas de `bdd.sql` es:

`personas`, `roles`, `permisos`, `permisos_roles`, `marcas`, `categorias`,
`precios`, `productos`, `detalles_producto`, `detalles_precio`, `ingredientes`,
`usuarios`, `proveedores`, `clientes`, `vendedores`, `locales`, `mesas`,
`stocks`, `cajas`, `timbrados`, `secuencias_venta`, `ventas`, `detalle_venta`,
`cuotas_venta`, `pagos_venta`, `compras`, `detalle_compra`, `egresos`,
`ordenes`, `reservas`, `cuotas_compra` y `pagos_compra`.

### 7. Migrar datos existentes y mantener semillas

`bdd.sql` recrea las tablas; no es una migración apropiada para una base con
datos que deban conservarse. Para una base existente:

1. Preparar una migración compatible con Turso/libSQL y probarla en una copia.
2. Añadir el campo de manera transitoria, poblar las filas históricas y
   establecer el valor de backfill de forma explícita. Si no se conoce el actor
   histórico, identificarlo como una cuenta de sistema/migración real, no como
   un usuario humano escogido al azar.
3. Aplicar y verificar `NOT NULL` y la FK a `usuarios(id)`. Si la operación
   requiere reconstruir tablas en SQLite/libSQL, conservar índices, triggers,
   checks y relaciones existentes.
4. Revisar todos los scripts de semillas, fixtures, comandos administrativos
   y pruebas que insertan directamente en esas tablas.
5. Mantener alineado el trigger que crea la mesa Delivery: debe asignar
   `actualizado_por` desde el local que lo originó, o usar una regla explícita
   de actor de sistema si el trigger se ejecuta en otro contexto.
6. Desplegar el backend que envía el actor antes de exigir el campo NOT NULL en
   producción, o coordinar el despliegue para evitar que versiones antiguas
   sigan insertando sin ese dato.

En `bdd_prueba.sql`, los datos actuales usan al usuario de prueba `1`; cambiar
ese ID si las semillas dejan de garantizar que exista ese usuario.

### 8. Añadir pruebas que demuestren atribución correcta

Para cada módulo, cubrir al menos:

- POST: persiste el ID del usuario autenticado.
- PUT y PATCH: reemplazan al actor anterior con el usuario que modifica la fila.
- Request manipulado con `actualizado_por` de otro usuario: el backend lo
  ignora y persiste el actor autenticado.
- Identidad ausente o inválida: la operación falla antes de escribir.
- FK a usuario inexistente: la escritura falla y el error no se convierte en
  una respuesta de éxito.
- Operaciones especiales, escritores hijos, procesos de sistema, `increment`
  y soft delete: todas conservan una atribución definida.
- PATCH vacío: sigue devolviendo el error esperado y no persiste solo el actor.
- Una operación con varias escrituras: cada fila recibe el mismo actor; si se
  requiere atomicidad, un fallo intermedio revierte la operación completa.

Probar también las respuestas y sanitizadores para no romper los contratos de
API al introducir el campo.

### 9. Verificaciones de cobertura antes de cerrar

Ejecutar búsquedas para volver a revisar la cobertura:

```text
rg -n "@router\.(post|put|patch|delete)" src/infraestructura/api
rg -n "insert\(|update\(|increment\(|soft_delete\(|INSERT INTO|UPDATE\s+" src
rg -n "crear_|actualizar_|anular|recalcular|registrar" src/infraestructura/services src/shell/flujo
```

Para cada resultado de escritura, documentar uno de estos casos:

1. Recibe el actor autenticado y lo persiste.
2. Recibe y propaga un actor de sistema documentado.
3. No modifica la base de datos.

Validar además:

- `python -m pytest` y las pruebas específicas de los módulos cambiados.
- Ejecutar `bdd.sql` y `bdd_prueba.sql` en una base local desechable y comprobar
  que cada tabla persistente tiene el campo `NOT NULL`, que ninguna fila de
  prueba tiene actor nulo y que `PRAGMA foreign_key_check` no devuelve filas.
- Probar en una base Turso de staging las funciones/triggers/migraciones, no
  solo en SQLite local.
- Revisar el diff, los errores de tipos y el OpenAPI para confirmar que no se
  añadió el actor como dato editable del request.

## Revisión final de cobertura

El barrido del repositorio encontró 32 tablas persistentes y operaciones de
escritura distribuidas entre routers, repositorios, servicios y flujos internos.
No basta con modificar los endpoints CRUD principales: ventas/compras generan
filas relacionadas, las cuotas y los pagos tienen operaciones de recálculo,
`timbrado_service.py` modifica secuencias, y `print_service.py` actualiza
órdenes mediante tareas y ACKs WebSocket.

Antes de declarar el trabajo completo, comprobar una vez más que:

- cada `insert`, `update`, `increment`, anulación y escritura SQL directa recibe
  actor;
- los actores se propagan a hijos y procesos asíncronos;
- todas las tablas no transitorias de la lista tienen backfill válido y FK;
- los endpoints mantienen sus permisos y validaciones anteriores;
- ningún valor del cliente puede sustituir la identidad del token;
- ningún camino usa un actor ficticio o un valor silencioso por defecto;
- las pruebas cubren rutas CRUD, acciones especiales, workflows y servicios de
  sistema.

Si alguna escritura no puede atribuirse a una persona autenticada, debe
resolverse explícitamente como una operación de sistema antes de aplicar
`NOT NULL`; dejarla fuera del inventario causará fallos de integridad en tiempo
de ejecución.
