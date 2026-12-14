# Proyecto ORBON — Base de Datos de Ventas Industriales (ERGON)

Repositorio unificado del proyecto semestral de **Bases de Datos** (Prácticas 1 a 8), consolidado en una sola estructura que permite ejecutar el sistema completo de extremo a extremo y, al mismo tiempo, recorrer la evolución incremental del diseño desde el modelado conceptual hasta la normalización 3FN/BCNF y el álgebra relacional.

## Integrantes

| Integrante | Boleta | Grupo | Carrera |
|---|---|---|---|
| **Brenda Roa Venegas** | 2025630789 | 3BV1 | Ingeniería en Inteligencia Artificial (ESCOM — IPN) |
| **Omar Flores Olivares** | 2025630831 | 3BV1 | Ingeniería en Inteligencia Artificial (ESCOM — IPN) |

- **SGBD principal:** PostgreSQL 17 (mediante Docker Compose)
- **Dominio del proyecto propio:** Ventas y envíos de aceites industriales en tres líneas de producto (`OMNIGOLD`, `HYVOLT`, `HYPRENE`), respaldado por un conjunto sintético de 2,702 registros (`datos/base_datos_pedidos2.xlsx`).
- **Proyecto asignado (trabajo paralelo):** *Obra Pública Municipal* — Almacén dimensional geoespacial ([Fork en GitHub](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH)).

---

## Estructura del Proyecto

```text
Proyecto-ORBON/
├── compose.yaml                 # Orquestación Docker (PostgreSQL 17 + runner automatizado)
├── .env.example                 # Plantilla unificada de variables de entorno
├── .gitignore                   # Exclusiones de control de versiones
├── datos/                       # Dataset sintético único (base_datos_pedidos2.xlsx)
├── db/
│   ├── migraciones/             # Evolución incremental del esquema SQL (000 → 003)
│   ├── seguridad/               # Roles, permisos y pruebas de privilegios
│   ├── pruebas/                 # Pruebas de dominios, integridad referencial y DML
│   └── consultas/               # 13 consultas SQL equivalentes a Álgebra Relacional
├── scripts/                     # Carga masiva, benchmark INSERT vs COPY, runner y RelaX
│   └── relax/                   # Exportador y muestra normalizada para RelaX (grupo.txt)
├── docs/
│   ├── evolucion/               # Historia técnica del proyecto propio fase por fase (01 → 06)
│   ├── investigacion/           # Artículos científicos, resúmenes, exposición y propuestas
│   └── fundamentos/             # Trabajo individual inicial de Git y Docker (Práctica 1)
├── proyecto-asignado/           # Levantamiento, diagramas, cambios SQL, integridad y FN del DWH
├── evidencias/                  # Capturas de ejecución del proyecto propio (operación y RelaX)
└── papelera/                    # Archivos duplicados, versiones anteriores y temporales archivados
```

---

## Evolución del Proyecto a lo Largo del Semestre

| Etapa | Prácticas | Hito Técnico | Documentación y Artefactos |
|---|---|---|---|
| **01. Fundamentos y Modelado ER** | P1 | Control de versiones (Git/GitHub), contenedores Docker, estado del arte y primer diagrama ER | [docs/evolucion/01-modelado-er/](./docs/evolucion/01-modelado-er/) · [docs/fundamentos/](./docs/fundamentos/) |
| **02. Modelado EER y Requisitos** | P2 | Requisitos ampliados, jerarquías de especialización (notación Chen y Crow's Foot) y propuestas | [docs/evolucion/02-modelado-eer/](./docs/evolucion/02-modelado-eer/) · [docs/investigacion/](./docs/investigacion/) |
| **03. Transformación Relacional** | P3 | Inventario EER, transformación a tablas, diccionario de datos y esquema SQL base (`000`) | [docs/evolucion/03-modelo-relacional/](./docs/evolucion/03-modelo-relacional/) · [db/migraciones/000-esquema-base.sql](./db/migraciones/000-esquema-base.sql) |
| **04. Dominios, Seguridad y Carga** | P4 | Dominios (`001`), roles/permisos, carga masiva con `COPY` y benchmark contra `INSERT` | [docs/evolucion/04-dominios-y-carga/](./docs/evolucion/04-dominios-y-carga/) · [db/seguridad/](./db/seguridad/) · [scripts/poblar.py](./scripts/poblar.py) |
| **05. Integridad Referencial y DML** | P5 | Llaves foráneas compuestas (`002`), pruebas referenciales, edición de valores y transacciones | [docs/evolucion/05-integridad-y-dml/](./docs/evolucion/05-integridad-y-dml/) · [db/pruebas/](./db/pruebas/) |
| **06. Normalización y Álgebra Relacional** | P6–P8 | Dependencias funcionales, migración a 3FN/BCNF (`003`), 13 consultas SQL, RelaX y runner en Docker | [docs/evolucion/06-normalizacion-y-algebra/](./docs/evolucion/06-normalizacion-y-algebra/) · [db/consultas/](./db/consultas/) · [scripts/relax/](./scripts/relax/) |

---

## Ejecución Rápida (Un Solo Comando)

Con Docker Desktop activo, desde la raíz `Proyecto-ORBON/`:

```bash
docker compose up --build --abort-on-container-exit
```

Con las credenciales de prueba por defecto (o configurando `.env` a partir de `.env.example`), este comando:
1. Levanta **PostgreSQL 17** (`pg-orbon` en `127.0.0.1:5434`, base `ventas_industriales`) aplicando automáticamente las migraciones `000`, `001` y `002`.
2. Carga los **2,702 registros** desde `datos/base_datos_pedidos2.xlsx` y aplica `db/migraciones/003-normalizacion.sql` para poblar el modelo normalizado en **3FN/BCNF** (10 tablas: `modelo_producto`, `producto`, `cliente`, `estado_ubicacion`, `ciudad_ubicacion`, `sucursal`, `transportista`, `pedido`, `detalle`, `envio`).
3. Ejecuta las **13 consultas SQL** en `db/consultas/` mostrando pregunta de negocio, expresión en álgebra relacional y tabla de resultados.
4. Regenera `scripts/relax/grupo.txt` directamente desde PostgreSQL.

Para reiniciar la base y el volumen desde cero:

```bash
docker compose down -v
```

### Ejecución Manual de Scripts de Prácticas 4 y 5 (Opcional)

Si deseas ejecutar la carga manual con `usuario_app`, aplicar roles o correr el benchmark `INSERT` vs `COPY`:

1. Copia `.env.example` a `.env`, define `APP_DB_PASSWORD`, `CONSULTA_DB_PASSWORD` y `ADMIN_DB_PASSWORD` y cárgalas en tu terminal.
2. Instala las dependencias de Python:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r .\scripts\requirements.txt
   ```
3. Aplica permisos y pruebas sobre la base levantada (`docker compose up -d db`):
   - Regeneración sintética (opcional): `scripts/generar-datos-sinteticos.py`
   - Seguridad: `db/seguridad/permisos.sql` y `db/seguridad/pruebas-permisos.sql`
   - Carga y benchmark: `scripts/poblar.py` y `scripts/comparar-copy-insert.py`
   - Validación SQL: `db/pruebas/pruebas-dominio.sql`, `db/pruebas/pruebas-referenciales.sql` y `db/pruebas/edicion-de-valores.sql`

---

## Proyecto Asignado (Obra Pública Municipal — DWH)

Todo el seguimiento del proyecto asignado a lo largo del semestre se concentra en [`proyecto-asignado/`](./proyecto-asignado/):

- **Fork ejecutado:** [OmarFloresIIA/PublicMunicipalWorks_DWH](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH) · Rama: `TestDefinitivo` · Commit base: [`7ecb6ea`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH/commit/7ecb6ea) · Primer commit del equipo: [`07ee0c5`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH/commit/07ee0c5284094966bf1645803846c3d95fee324f)
- **Diagramas:** [Modelo Conceptual EER](./proyecto-asignado/diagramas/Modelo-Entidad-Relacion-Extendido.png) · [Modelo Relacional](./proyecto-asignado/diagramas/Modelo-Relacional.png)
- **Levantamiento y correspondencia (P2):** [Levantamiento.md](./proyecto-asignado/levantamiento/Levantamiento.md) · [correspondencia-con-el-esquema.md](./proyecto-asignado/levantamiento/correspondencia-con-el-esquema.md)
- **Análisis y cambios SQL (P3):** [analisis-del-esquema.md](./proyecto-asignado/analisis-y-cambios/analisis-del-esquema.md) · [comparacion-eer-relacional.md](./proyecto-asignado/analisis-y-cambios/comparacion-eer-relacional.md)
  - Brenda ([Issue #16](https://github.com/oatbrend/PRACTICA2-DB/issues/16)): [cambio-oatbrend.md](./proyecto-asignado/analisis-y-cambios/cambios-oatbrend/cambio-oatbrend.md)
  - Omar ([Issue #11](https://github.com/oatbrend/PRACTICA2-DB/issues/11)): [cambio-OmarFloresIIA.md](./proyecto-asignado/analisis-y-cambios/cambios-OmarFloresIIA/cambio-OmarFloresIIA.md)
- **Pruebas de dominio e integridad del almacén (P4–P5):** [pruebas-proyecto-asignado.md](./proyecto-asignado/pruebas-e-integridad/pruebas-proyecto-asignado.md) · [integridad-almacen.md](./proyecto-asignado/pruebas-e-integridad/integridad-almacen.md)
- **Formas normales del almacén dimensional (P6–P8):** [almacen-y-formas-normales.md](./proyecto-asignado/normalizacion/almacen-y-formas-normales.md)

### Registro de Issues Propuestos (Práctica 2)
- **Brenda Roa Venegas:** [#14](https://github.com/oatbrend/PRACTICA2-DB/issues/14) · [#15](https://github.com/oatbrend/PRACTICA2-DB/issues/15) · [#16](https://github.com/oatbrend/PRACTICA2-DB/issues/16) (ejecutado en P3)
- **Omar Flores Olivares:** [#11](https://github.com/oatbrend/PRACTICA2-DB/issues/11) (ejecutado en P3) · [#12](https://github.com/oatbrend/PRACTICA2-DB/issues/12) · [#13](https://github.com/oatbrend/PRACTICA2-DB/issues/13)

---

## Declaración de Uso de IA Generativa

Durante el semestre se utilizaron herramientas de IA generativa como apoyo técnico y de documentación:
- **NotebookLM:** estudio y síntesis de artículos científicos.
- **Claude (Anthropic):** validación de cardinalidades EER, generación controlada del conjunto de datos sintéticos (`base_datos_pedidos2.xlsx`) y apoyo en scripts y documentación.
- **Gemini (Google):** guía para el levantamiento y comprensión del esquema DDL del proyecto asignado, y apoyo en automatización y guía teórica.
- **ChatGPT:** apoyo mediante enlace al fork de GitHub en los ejercicios de cambios SQL (Práctica 3).

Todas las dependencias funcionales, normalizaciones, migraciones SQL y salidas de consultas fueron verificadas contra las reglas de negocio y ejecuciones reales en PostgreSQL.
