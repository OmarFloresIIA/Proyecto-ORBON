# Tercer Parcial — Mejoras Implementadas en el Proyecto Asignado (`PublicMunicipalWorks_IJCOPI`)

- **Repositorio fork del equipo:** [OmarFloresIIA/PublicMunicipalWorks_IJCOPI](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI)
- **Rama:** `main`
- **Equipo:** Brenda Roa Venegas y Omar Flores Olivares · Grupo 3BV1 (ESCOM — IPN)

---

## 1. Registro de Commits

| Mejora | Commit | Mensaje |
| --- | --- | --- |
| **Mejora 1:** Ajuste por inflación (INPC INEGI 2020–2025) en C1 | [`360f86a`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/360f86abb48ab69d18a0b631175ca0651784ccbf) | `Add INEGI INPC 2020-2025 catalog and inflation-adjusted C1 anomaly view` |
| **Mejora 2:** Paginación segura (`limit` y `offset`) en `GET /api/public/obras` | [`df29e66`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/df29e66bd9d15971515cab958ab9b9dace2d6a91) | `Add validated pagination (limit and offset) to GET /api/public/obras` |

---

## 2. Mejora 1 — Ajuste por inflación (INPC 2020–2025) en el criterio de costo C1

### Dónde está el cambio
- `db/arquitectura/INPC_Y_C1_REAL.sql`: crea `warehouse.dim_inpc` con el INPC promedio anual oficial del INEGI (base 2a quincena de julio 2018 = 100) para 2020–2025 y el factor de deflación a pesos constantes de 2025 (`INPC_2025 / INPC_anio`), además de la vista aditiva `warehouse.v_anomalias_c1_inpc` que calcula `costo_real_2025` y reevalúa el criterio **C1** (`|z-score| > 3.0` por `tipo_obra`) sin alterar `warehouse.v_anomalias_deteccion` (que conserva intactas sus 29,928 filas y 496 alertas originales).
- `lakehouse/consultas/09_comparativa_c1_inpc.pg.sql`: consulta reproducible que muestra el catálogo INPC, la comparativa agregada por año (Antes nominal vs. Después INPC 2025) y 15 ejemplos de obras cuya clasificación C1 cambió.
- `docker/compose.yml`: monta `INPC_Y_C1_REAL.sql` como `04_inpc_c1.sql` en `/docker-entrypoint-initdb.d/` para despliegues limpios.

### Cómo se ejecuta
Desde la raíz de `PublicMunicipalWorks_IJCOPI` con el contenedor `obras-publicas-db-1` en ejecución:

```powershell
# Si es una base ya existente, aplicar el catálogo y la vista:
Get-Content -Raw "db\arquitectura\INPC_Y_C1_REAL.sql" | docker exec -i obras-publicas-db-1 psql -v ON_ERROR_STOP=1 -U obras -d obras_publicas

# Ejecutar la comparativa Antes vs. Después:
Get-Content -Raw "lakehouse\consultas\09_comparativa_c1_inpc.pg.sql" | docker exec -i obras-publicas-db-1 psql -v ON_ERROR_STOP=1 -U obras -d obras_publicas
```

### Evidencia comparable: ANTES (Nominal) vs. DESPUÉS (Real INPC 2025)

| Periodo | Registros | C1 ANTES (Nominal) | C1 DESPUÉS (Real INPC 2025) | Delta alertas | Nuevas alertas reales | Falsos positivos por inflación | `z` promedio ANTES | `z` promedio DESPUÉS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **2024** (factor `1.037764`) | 14,964 | 63 | 68 | **+5** | 5 | 0 | 0.6399 | 0.6447 |
| **2025** (factor `1.000000`) | 14,964 | 595 | 580 | **-15** | 0 | 15 | 0.7442 | 0.7407 |
| **TOTAL** | **29,928** | **658** | **648** | **-10** | **5** | **15** | **0.6921** | **0.6927** |

**Ejemplos de obras cuya clasificación C1 cambió al ajustar por inflación:**

| Año-Mes | Obra | Tipo de obra | Costo nominal | Costo real 2025 | `z` ANTES | `z` DESPUÉS | `Δz` | C1 ANTES → DESPUÉS |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2024-10 | `OBRA-0542` | Rehabilitación de camino rural | \$225,413.93 | \$233,926.46 | 2.9619 | 3.0928 | +0.1309 | `f` → **`t`** |
| 2024-11 | `OBRA-0918` | Construcción de sistema de alcantarillado | \$250,177.52 | \$259,625.22 | 2.9767 | 3.1068 | +0.1301 | `f` → **`t`** |
| 2024-12 | `OBRA-0855` | Construcción de escuela primaria | \$243,834.04 | \$253,042.19 | 2.9030 | 3.0282 | +0.1252 | `f` → **`t`** |
| 2025-05 | `OBRA-0851` | Mejoramiento de camino vecinal | \$284,059.95 | \$284,059.95 | 3.0076 | 2.9827 | -0.0249 | `t` → **`f`** |
| 2025-08 | `OBRA-0225` | Construcción de puente peatonal | \$290,745.91 | \$290,745.91 | 3.0020 | 2.9797 | -0.0223 | `t` → **`f`** |

### Captura de verificación
![Mejora 1 — Catálogo INPC y comparativa C1 nominal vs. real](../evidencias/parcial-3/asignado-01-mejora-inpc-c1.jpg)

---

## 3. Mejora 2 — Paginación segura (`limit` y `offset`) en `GET /api/public/obras`

### Dónde está el cambio
- `backend/routes/public.py`: agrega `_parse_pagination_params()` con validación estricta de `limit` (por defecto `50`, máximo `200`, entero `>= 1`) y `offset` (por defecto `0`, entero `>= 0`). Entradas inválidas o intentos de inyección (`limit=0`, `limit=-5`, `limit=50;DROP TABLE obra`, `offset=-1`) responden `400 Bad Request`. La consulta es 100% parametrizada (`LIMIT %s OFFSET %s` vía SQLAlchemy/psycopg2) con orden determinista (`ORDER BY id_obra ASC`), filtrando `Informes` y `PresupuestoObra` únicamente para las obras de la página solicitada y conservando retrocompatibilidad con `success`, `message`, `data` más el bloque `pagination: { total, limit, offset, has_more }`.

### Cómo se ejecuta
Con `obras-publicas-db-1` y `obras-publicas-api-1` activos en `http://localhost:5000`:

```bash
curl "http://localhost:5000/api/public/obras?limit=50&offset=0"
curl "http://localhost:5000/api/public/obras?limit=50&offset=50"
curl "http://localhost:5000/api/public/obras?limit=50&offset=1200"
```

### Evidencia comparable: ANTES (sin paginación) vs. DESPUÉS (paginado)

| Escenario | Endpoint | Filas devueltas | Tamaño (bytes / KB) | Tiempo mediana (ms) | Tiempo promedio (ms) | Metadatos `pagination` |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **ANTES** (sin paginación) | `/api/public/obras` | 1,247 | 762,626 B (**744.75 KB**) | **773.73 ms** | 800.36 ms | *(no existía)* |
| **DESPUÉS** (página 1) | `/api/public/obras?limit=50&offset=0` | 50 (`OBRA-0001`..`0050`) | 30,432 B (**29.72 KB**) | **47.91 ms** (**-93.8%**) | 73.46 ms | `total: 1247, limit: 50, offset: 0, has_more: true` |
| **DESPUÉS** (página 2) | `/api/public/obras?limit=50&offset=50` | 50 (`OBRA-0051`..`0100`) | 30,699 B (**29.98 KB**) | **52.99 ms** (**-93.2%**) | 53.41 ms | `total: 1247, limit: 50, offset: 50, has_more: true` |
| **DESPUÉS** (default) | `/api/public/obras` | 50 (`OBRA-0001`..`0050`) | 30,432 B (**29.72 KB**) | **58.87 ms** (**-92.4%**) | 70.27 ms | `total: 1247, limit: 50, offset: 0, has_more: true` |
| **DESPUÉS** (tope máx.) | `/api/public/obras?limit=999&offset=0` | 200 (tope aplicado) | 122,079 B (**119.22 KB**) | 128.20 ms | 126.72 ms | `total: 1247, limit: 200, offset: 0, has_more: true` |
| **DESPUÉS** (última pág.) | `/api/public/obras?limit=50&offset=1200` | 47 (`OBRA-1201`..`1247`) | 28,798 B (**28.12 KB**) | 44.09 ms | 49.82 ms | `total: 1247, limit: 50, offset: 1200, has_more: false` |

- **Reducción de tamaño de respuesta:** **-96.0%** (`744.75 KB` → `29.72 KB`).
- **Aceleración de respuesta:** **~15x–16x** (`773.73 ms` → `~48–53 ms`).
- **Validación de seguridad:** `/api/public/obras?limit=0` y `/api/public/obras?limit=50;DROP%20TABLE%20obra` devuelven `400 Bad Request` sin ejecutar código SQL inyectado.

### Captura de verificación
![Mejora 2 — Paginación y validación en GET /api/public/obras](../evidencias/parcial-3/asignado-02-mejora-paginacion-api.jpg)
