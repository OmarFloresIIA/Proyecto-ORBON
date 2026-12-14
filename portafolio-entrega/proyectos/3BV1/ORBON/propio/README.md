# Original project · ORBON (ERGON Industrial Sales)

## Run and verify

- **Tested environment.** PostgreSQL 17 (`postgres:17` on Docker Compose, container `pg-ventas-expo`, port `127.0.0.1:5434 → 5432`), Python 3 + Flask `3.1.0` + Flask-CORS `5.0.1` + `psycopg2-binary >= 2.9.10` (`127.0.0.1:5000` on Windows / `127.0.0.1:5001` on macOS), ngrok HTTPS tunnel, and static frontend on GitHub Pages.
- **Setup.** Sample configuration without credentials: [`.env.example`](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/backend-orbon/.env.example).
  ```powershell
  # From Proyecto-ORBON/backend-orbon (Windows PowerShell):
  .\iniciar.ps1
  # Or on macOS / Linux:
  bash iniciar.sh

  # Expose the local API over HTTPS (second terminal):
  ngrok http 127.0.0.1:5001
  ```
  The startup script creates `.env` from `.env.example`, starts PostgreSQL 17, runs migrations `000`–`003` and role permissions (`usuario_app`, `usuario_consulta`, `usuario_admin`), loads the 2,702 synthetic records from `base_datos_pedidos2.xlsx`, and starts Flask.
- **Submitted revision.** [OmarFloresIIA/Proyecto-ORBON (`main`)](https://github.com/OmarFloresIIA/Proyecto-ORBON).
- **Public demo.** [Public web application & GitHub Pages](https://omarfloresiia.github.io/Proyecto-ORBON/). Includes project overview, ER/EER/Relational diagrams, live order tracking, client directory, and new client registration. To verify persistence, register a test client (e.g. `#42`) and run `SELECT numerocliente, razonsocial, tipocliente, rfc, estadoorigen, correocliente FROM cliente WHERE numerocliente = 42;` in PostgreSQL.

<p>
  <a href="#partial-1"><img alt="See Partial 1" src="https://img.shields.io/badge/Partial%201-6F1D46?style=for-the-badge"></a>
  <a href="#partial-2"><img alt="See Partial 2" src="https://img.shields.io/badge/Partial%202-6F1D46?style=for-the-badge"></a>
  <a href="#partial-3"><img alt="See Partial 3" src="https://img.shields.io/badge/Partial%203-6F1D46?style=for-the-badge"></a>
  <a href="../README.md"><img alt="Back to the portfolio" src="https://img.shields.io/badge/Portfolio-116466?style=for-the-badge"></a>
</p>

## Partial 1

- **Project idea.** Ergon (industrial specialty oils: `OMNIGOLD`, `HYVOLT`, `HYPRENE`) lacked a centralized relational database to manage B2B sales, national and export clients, plant branches, shipments, freight costs, and net USD margins. The system serves the commercial, logistics, and finance teams. Full documentation: [Ejercicio5.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/evolucion/01-modelado-er/Ejercicio5.md).
- **Models.**
  - [ER diagram](docs/img/parcial-1/01-er.png) · [EER diagram (Chen)](docs/img/parcial-1/02-eer.png) · [Complete relational model (10 tables)](docs/img/parcial-1/03-relacional.jpg) · [Transformation & EER mapping](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/evolucion/03-modelo-relacional/transformacion.md) · [DDL scripts (`000`–`003`)](https://github.com/OmarFloresIIA/Proyecto-ORBON/tree/main/db/migraciones).
  - **Strong entities:** `cliente`, `transportista`, `producto`, `pedido`. **Weak entities (identifying dependency):** `sucursal` (`PK(numeroCliente, claveSucursal)` with `ON DELETE CASCADE`) and `detalle` (`PK(folio, claveParcial)` with `ON DELETE CASCADE`). **Ternary relationship:** `envio` (`PK(numeroGuia)`, `UQ(folio)`, composite FKs `(folio, numeroCliente)` → `pedido` and `(numeroCliente, claveSucursal)` → `sucursal`).
  - **Specializations (Single Table per Hierarchy with `CHECK` constraints):**
    - `cliente` → `{Nacional, Exportacion}` (**total, disjoint**): discriminator `tipoCliente` enforced by `ck_tipo_cliente` and `ck_subtipo_cliente` in `000-esquema-base.sql`.
    - `producto` → `{Omnigold, Hyvolt, Hyprene}` (**total, disjoint**): enforced by `fk_producto_modelo` (`modelo_producto`) and `ck_subtipo_producto_por_modelo` in `003-normalizacion.sql`.
    - `transportista` → `{Nacional, Internacional}` (**total, overlapping**): boolean flags `esNacional`, `esInternacional` enforced by `ck_transp_total`, `ck_transp_nacional`, and `ck_transp_internacional`.
- **Published landing page.** [https://omarfloresiia.github.io/Proyecto-ORBON/](https://omarfloresiia.github.io/Proyecto-ORBON/) · [Repository source](https://github.com/OmarFloresIIA/Proyecto-ORBON).

### Evidence for Partial 1

| Screenshot | What it verifies |
| --- | --- |
| [ER diagram](docs/img/parcial-1/01-er.png) | Initial conceptual entities, relationships, and cardinalities |
| [EER diagram](docs/img/parcial-1/02-eer.png) | Weak entities, ternary relationship (`Envio`), and 3 specialization hierarchies |
| [Relational model](docs/img/parcial-1/03-relacional.jpg) | Final 10-table relational model aligned 1:1 with the executed PostgreSQL DDL |
| [Public landing page](docs/img/parcial-1/04-landing-publica.jpg) | Published landing page identifying the project, problem, diagrams, and repository |

## Partial 2

- **Public application connected to the DBMS.** [https://omarfloresiia.github.io/Proyecto-ORBON/](https://omarfloresiia.github.io/Proyecto-ORBON/). Tested from outside the local network by submitting test client `#42` (`elspd`, `NACIONAL`) through the web form → ngrok → Flask API → PostgreSQL 17, increasing registered clients from `83` to `84`.
- **Architecture.** [Actual deployment architecture diagram](docs/img/parcial-2/arquitectura.svg): `Browser (HTTPS) → GitHub Pages (HTML5/CSS3/JS) → ngrok HTTPS tunnel (*.ngrok-free.dev) → Local Host Python 3 / Flask 3.1.0 API (127.0.0.1:5001, role usuario_app) → Docker container pg-ventas-expo (postgres:17, private port 127.0.0.1:5434 → 5432, database ventas_industriales, volume pgdata_expo)`.
- **Schema & Practices 6–8.** [Migrations `000`–`003`](https://github.com/OmarFloresIIA/Proyecto-ORBON/tree/main/db/migraciones), [Normalization to 3FN/BCNF (`modelo_producto`, `estado_ubicacion`, `ciudad_ubicacion`)](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/evolucion/06-normalizacion-y-algebra/normalizacion.md), and [13 relational algebra queries compared in RelaX & SQL](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/evolucion/06-normalizacion-y-algebra/algebra.md) ([RelaX evidence](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/evidencias/p6-8-algebra-y-relax/evidencias.md)).
- **Verification.** Verified test client `#42` directly in PostgreSQL (`ventas_industriales`) via pgAdmin (`SELECT * FROM UltimosCinco` / `WHERE numerocliente = 42`).

### Evidence for Partial 2

| Screenshot | What it verifies |
| --- | --- |
| [Public application entry screen](docs/img/parcial-2/01-app-entrada.jpg) | Public URL connected (`En línea`) with live KPIs (`83` clients, `500` orders, `452` shipments) |
| [Registration flow](docs/img/parcial-2/02-app-registro.png) | Test client `#42` (`elspd`) registered through the public form (counter updated to `84`) |
| [Backend connection to the DBMS](docs/img/parcial-2/03-backend-sgbd.jpg) | Docker `pg-ventas-expo` running with 10 normalized tables and Flask listening on `127.0.0.1:5001` (no credentials shown) |
| [SELECT for the same record](docs/img/parcial-2/04-select-registro.jpg) | `SELECT` in pgAdmin confirming client `#42` (`elspd`, `NACIONAL`) persisted in PostgreSQL |

Separate architecture diagram: [Deployment architecture diagram](docs/img/parcial-2/arquitectura.svg).

## Partial 3

- **Finished application.** [https://omarfloresiia.github.io/Proyecto-ORBON/](https://omarfloresiia.github.io/Proyecto-ORBON/) · [Repository](https://github.com/OmarFloresIIA/Proyecto-ORBON). Integrates project documentation & interactive diagram viewer, live order & shipment tracking with status updates (`PATCH /pedidos/<folio>/estatus`), national/export client directory with search filters, and validated client registration (`POST /clientes`) using parameterized queries (`%s`) and least-privilege `usuario_app`.
- **Reproduction & applicable practices (Practices 1–8).** [Domain & referential tests](https://github.com/OmarFloresIIA/Proyecto-ORBON/tree/main/db/pruebas), [Role & permission tests](https://github.com/OmarFloresIIA/Proyecto-ORBON/tree/main/db/seguridad), [13 SQL queries](https://github.com/OmarFloresIIA/Proyecto-ORBON/tree/main/db/consultas), and automated Docker runner (`docker compose up --build --abort-on-container-exit`). Group 3BV1 completed through Practice 8.
- **Final models.** [Final relational diagram (10 tables)](docs/img/parcial-1/03-relacional.jpg) aligned 1:1 with [`000-esquema-base.sql`](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/db/migraciones/000-esquema-base.sql) through [`003-normalizacion.sql`](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/db/migraciones/003-normalizacion.sql).
- **Demo.** [YouTube demo video — ORBON](https://youtu.be/AUEYb0LRWOY).

### Evidence for Partial 3

| Screenshot | What it verifies |
| --- | --- |
| [Public entry screen](docs/img/parcial-3/01-inicio.jpg) | Public access to the final system online (`En línea`) |
| [Order tracking](docs/img/parcial-3/02-pedidos.jpg) | Main operation: live orders, statuses, shipping guides, and USD totals |
| [Client directory](docs/img/parcial-3/03-clientes.png) | Secondary feature: national & export client directory with filters |
| [Registration](docs/img/parcial-3/04-registro.png) | Persisted test client `#42` (`elspd`) updating live counters |
| [Diagrams & documentation](docs/img/parcial-3/05-diagramas.jpg) | Integrated ER, EER, final 3FN/BCNF relational diagrams, and DDL links |

## Contributions and credits

| Team member | Contribution | Evidence |
| --- | --- | --- |
| Brenda Roa Venegas | Domains, referential integrity, permissions, `sucursal` normalization, RelaX queries, macOS backend & ngrok deployment | [Commits](https://github.com/OmarFloresIIA/Proyecto-ORBON/commits/main) |
| Omar Flores Olivares | Docker PostgreSQL 17 setup, migrations, `COPY` loader, `producto` normalization, landing page & GitHub Pages deployment | [Commits](https://github.com/OmarFloresIIA/Proyecto-ORBON/commits/main) |

**Credits & Generative AI Disclosure:** Synthetic industrial oil dataset (`base_datos_pedidos2.xlsx`, 2,702 rows) generated for academic purposes. Generative AI tools (NotebookLM, Claude, Gemini, ChatGPT) were used as technical and documentation support; all schemas, functional dependencies, migrations, and SQL outputs were verified directly on PostgreSQL 17.
