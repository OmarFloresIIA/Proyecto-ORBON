# Ejercicio 2.6. Cambio individual — Omar Flores Olivares

## Relación seleccionada

**DETALLE pertenece a PEDIDO**: `detalle.folio` referencia a `pedido.folio`.

En el esquema original la acción es `ON DELETE CASCADE`. Se propone cambiarla a `ON DELETE RESTRICT` para proteger los renglones de una venta: si un pedido ya tiene detalles, no se puede borrar directamente. Primero se debe revisar y eliminar explícitamente cada detalle, y después el pedido. Se conserva `ON UPDATE CASCADE`.

## Cambio SQL

Archivo: [`002-referencias-omar.sql`](./002-referencias-omar.sql).

```sql
ALTER TABLE detalle DROP CONSTRAINT fk_detalle_pedido;

ALTER TABLE detalle
  ADD CONSTRAINT fk_detalle_pedido
  FOREIGN KEY (folio)
  REFERENCES pedido (folio)
  ON DELETE RESTRICT
  ON UPDATE CASCADE;
```

## Pruebas y conteos reales observados

Archivo ejecutado: [`prueba-omar.sql`](./prueba-omar.sql). La secuencia corre dentro de una transacción (`BEGIN ... ROLLBACK`) creando un cliente (`99300001`), un pedido (`99300001`) y un renglón de detalle (`claveparcial = 1`) temporales para no alterar los registros base de la base de datos (`500` pedidos y `1,500` detalles).

### Resumen de conteos de las dos pruebas

| Prueba | Operación ejecutada | Respuesta de PostgreSQL | `detalles` (folio `99300001`) | `pedido` (folio `99300001`) |
|---|---|---|---:|---:|
| **Estado inicial** | `INSERT` de cliente, pedido y 1 detalle temporal | `INSERT 0 1` (×3) | **`detalles_antes = 1`** | **`1`** |
| **Prueba 1 (borrado directo bloqueado por `RESTRICT`)** | `DELETE FROM pedido WHERE folio = 99300001;` (vía `pg_temp.esperar_error_fk`) | **Rechazado — `SQLSTATE 23503`** (`update or delete on table "pedido" violates foreign key constraint "fk_detalle_pedido" on table "detalle"`) | **`1`** *(conservado)* | **`pedido_conservado = 1`** |
| **Prueba 2 (borrado explícito en orden: hijo $\to$ padre)** | `DELETE FROM detalle WHERE folio = 99300001;` seguido de `DELETE FROM pedido WHERE folio = 99300001;` | `DELETE 1` en `detalle`; `DELETE 1` en `pedido` | **`detalles_despues = 0`** | **`pedido_despues = 0`** |
| **Cierre de transacción** | `DELETE` del cliente temporal y `ROLLBACK;` | Transacción revertida limpiamente | **`0`** *(base sin alterar: `1,500` detalles)* | **`0`** *(base sin alterar: `500` pedidos)* |

### Salida verificada de las consultas de conteo en `prueba-omar.sql`

```text
-- Estado previo a la Prueba 1
 detalles_antes
----------------
              1
(1 row)

-- Prueba 1: intento de borrado directo con ON DELETE RESTRICT
NOTICE:  RESTRICT correcto: SQLSTATE 23503, mensaje: update or delete on table "pedido" violates foreign key constraint "fk_detalle_pedido" on table "detalle"

 pedido_conservado
-------------------
                 1
(1 row)

-- Prueba 2: borrado explícito de detalle y después de pedido
DELETE 1
DELETE 1
 detalles_despues | pedido_despues
------------------+----------------
                0 |              0
(1 row)

ROLLBACK
```

## Impacto y decisión para el dominio

- **Con `ON DELETE RESTRICT` (Prueba 1 y Prueba 2):** PostgreSQL bloquea la eliminación del pedido con `SQLSTATE 23503` mientras exista al menos un renglón (`detalles_antes = 1` $\to$ `pedido_conservado = 1`), obligando a borrar primero el detalle y luego el pedido (`detalles_despues = 0`, `pedido_despues = 0`).
- **Con `ON DELETE CASCADE` (regla original del esquema):** al ejecutar `DELETE FROM pedido`, el gestor elimina automáticamente tanto el pedido (`1` $\to$ `0`) como todos sus detalles asociados (`1` $\to$ `0`) en una sola operación.
- **Conclusión:** para este modelo, `CASCADE` es la acción más adecuada porque `DETALLE` es una entidad débil por identificación respecto a `PEDIDO` y no tiene sentido sin él. Si se necesita conservar el historial comercial, el borrado lógico del pedido (`activo = FALSE`) es preferible a impedir el borrado por clave foránea. `RESTRICT` se probó como alternativa para observar su efecto y confirmar la protección contra borrados accidentales, pero no se adopta como regla definitiva.
