# Database projects · ORBON

Semester 2027-1 · 3BV1 · IPN · ESCOM

<p align="center">
  <a href="#partial-1"><img alt="See Partial 1" src="https://img.shields.io/badge/Partial%201-6F1D46?style=for-the-badge"></a>
  <a href="#partial-2"><img alt="See Partial 2" src="https://img.shields.io/badge/Partial%202-6F1D46?style=for-the-badge"></a>
  <a href="#partial-3"><img alt="See Partial 3" src="https://img.shields.io/badge/Partial%203-6F1D46?style=for-the-badge"></a>
</p>

Format reference · [Android coursework repository](https://github.com/gabrielhuav/MobileApp-Coursework-2027-1) · [Android project README example](https://github.com/gabrielhuav/MobileApp-Coursework-2027-1/blob/main/plantillas/README_PROYECTO.md)

| Team member | GitHub | Contribution |
| --- | --- | --- |
| Brenda Roa Venegas | [@oatbrend](https://github.com/oatbrend) | Domain constraints, referential integrity, role-based permissions, `sucursal` 3FN/BCNF normalization (`estado_ubicacion`, `ciudad_ubicacion`), relational algebra & RelaX verification, Mac Flask/ngrok deployment, article analysis, and improvement proposals |
| Omar Flores Olivares | [@OmarFloresIIA](https://github.com/OmarFloresIIA) | PostgreSQL 17 Docker setup, migrations (`000`–`003`), bulk `COPY` loading, `producto` 3FN/BCNF normalization (`modelo_producto`), landing page & GitHub Pages deployment, assigned DWH setup, relational algebra queries, and implementation of Partial 3 improvements (`INPC` C1 & `/api/public/obras` pagination) |

[Team pull request]([PENDIENTE_URL_PR]). Each student pastes this URL in their own Classroom submission. All team members use the same pull request URL.

## Partial 1

| Project | Evidence |
| --- | --- |
| [Original project · ORBON (ERGON Industrial Sales)](propio/README.md#partial-1) | Project idea, ER diagram, EER diagram, complete relational model (10 tables in 3FN/BCNF), and the published landing page on GitHub Pages |
| [Assigned project · Municipal Public Works DWH (`PublicMunicipalWorks_DWH` / `IJCOPI`)](principal/README.md#partial-1) | Original article reading, repository and revision (`TestDefinitivo`, commit `7ecb6ea`), local Docker setup, and schema correspondence |

### Gallery · Partial 1

| Original project · 4 captures | Assigned project · 4 captures |
| --- | --- |
| [![ER diagram](propio/docs/img/parcial-1/01-er.png)](propio/docs/img/parcial-1/01-er.png)<br>ER diagram (`Diagrama-ER-E5`) | [![Original article](principal/docs/img/parcial-1/01-articulo-original.jpg)](principal/docs/img/parcial-1/01-articulo-original.jpg)<br>Article identification (title, authors, source) |
| [![EER diagram](propio/docs/img/parcial-1/02-eer.png)](propio/docs/img/parcial-1/02-eer.png)<br>EER diagram (Chen notation) | [![Original repository and revision](principal/docs/img/parcial-1/02-repositorio-revision.jpg)](principal/docs/img/parcial-1/02-repositorio-revision.jpg)<br>Repository and revision reviewed |
| [![Complete relational model](propio/docs/img/parcial-1/03-relacional.jpg)](propio/docs/img/parcial-1/03-relacional.jpg)<br>Complete relational model (10 tables aligned 1:1 with DDL) | [![Downloaded local project folder](principal/docs/img/parcial-1/03-carpeta-descargada.png)](principal/docs/img/parcial-1/03-carpeta-descargada.png)<br>Downloaded and running local project in Docker |
| [![Public landing page](propio/docs/img/parcial-1/04-landing-publica.jpg)](propio/docs/img/parcial-1/04-landing-publica.jpg)<br>Public landing page (`omarfloresiia.github.io/Proyecto-ORBON/`) | [![Source, data, or schema](principal/docs/img/parcial-1/04-fuente-datos-esquema.png)](principal/docs/img/parcial-1/04-fuente-datos-esquema.png)<br>Database schema & tables verified against the article |

## Partial 2

| Project | Evidence |
| --- | --- |
| [Original project · ORBON (ERGON Industrial Sales)](propio/README.md#partial-2) | Public web application connected to PostgreSQL 17 via Flask API + ngrok, test client `#42` registration and SQL `SELECT` verification. [Deployment architecture diagram](propio/docs/img/parcial-2/arquitectura.svg) |
| [Assigned project · Municipal Public Works Lakehouse (`PublicMunicipalWorks_IJCOPI`)](principal/README.md#partial-2) | Updated IJCOPI extended manuscript, repository fork/clone per team member, 3 relational algebra queries with SQL & results, dimensional normalization analysis, and proposed improvements |

### Gallery · Partial 2

| Original project · 4 captures | Assigned project |
| --- | --- |
| [![Entry screen of the public application](propio/docs/img/parcial-2/01-app-entrada.jpg)](propio/docs/img/parcial-2/01-app-entrada.jpg)<br>Entry screen of the public application connected (`En línea`) | [![Updated manuscript](principal/docs/img/parcial-2/01-articulo-actualizado.jpg)](principal/docs/img/parcial-2/01-articulo-actualizado.jpg)<br>Updated IJCOPI extended manuscript (`Paper37_IJCOPI_v1_extendida`) |
| [![Test record submitted through the public application](propio/docs/img/parcial-2/02-app-registro.png)](propio/docs/img/parcial-2/02-app-registro.png)<br>Test client `#42` (`elspd`) submitted through the public web app | [![Repository cloned by OmarFloresIIA](principal/docs/img/parcial-2/clon-OmarFloresIIA.jpg)](principal/docs/img/parcial-2/clon-OmarFloresIIA.jpg)<br>Fork/clone of Omar Flores Olivares (`@OmarFloresIIA`) |
| [![Backend connection to the DBMS](propio/docs/img/parcial-2/03-backend-sgbd.jpg)](propio/docs/img/parcial-2/03-backend-sgbd.jpg)<br>Backend connection to PostgreSQL 17 (`pg-ventas-expo`, 10 tables in 3FN/BCNF) | [![Repository cloned by oatbrend](principal/docs/img/parcial-2/clon-oatbrend.jpg)](principal/docs/img/parcial-2/clon-oatbrend.jpg)<br>Fork/clone of Brenda Roa Venegas (`@oatbrend`) |
| [![SELECT shows the same test record](propio/docs/img/parcial-2/04-select-registro.jpg)](propio/docs/img/parcial-2/04-select-registro.jpg)<br>`SELECT` in pgAdmin verifying test client `#42` (`elspd`) | [![Relational algebra query 1](principal/docs/img/parcial-2/consulta-01.png)](principal/docs/img/parcial-2/consulta-01.png)<br>Query 1 ($\gamma$): progress reports count per public work |
| [![Deployment architecture diagram](propio/docs/img/parcial-2/arquitectura.svg)](propio/docs/img/parcial-2/arquitectura.svg)<br>Actual deployment architecture (`Browser → GitHub Pages → ngrok → Flask 3.1.0 → PostgreSQL 17`) | [![Relational algebra query 2](principal/docs/img/parcial-2/consulta-02.png)](principal/docs/img/parcial-2/consulta-02.png)<br>Query 2 ($\text{⟕}, \sigma, \pi, \bowtie, \gamma$): citizen participation by region |
| | [![Relational algebra query 3](principal/docs/img/parcial-2/consulta-03.jpg)](principal/docs/img/parcial-2/consulta-03.jpg)<br>Query 3 ($\bowtie, \sigma, \pi$): critical audit alerts |
| | [![Relational model](principal/docs/img/parcial-2/modelo-o-normalizacion.png)](principal/docs/img/parcial-2/modelo-o-normalizacion.png)<br>Operational relational model & dimensional normalization analysis |

## Partial 3

### Original project · ORBON (ERGON Industrial Sales)

ORBON is a normalized PostgreSQL 17 (10 tables in 3FN/BCNF) database system and public web application for managing B2B industrial oil sales (`OMNIGOLD`, `HYVOLT`, `HYPRENE`), national and export clients, plant branches, orders, line details, and logistics shipments. The frontend is published on GitHub Pages and communicates through an HTTPS ngrok tunnel with a Python/Flask REST API connected via the least-privilege `usuario_app` role and parameterized SQL queries.

<p>
  <a href="propio/README.md#partial-3"><img alt="Original project details" src="https://img.shields.io/badge/Project%20details-6F1D46?style=for-the-badge"></a>
  <a href="https://github.com/OmarFloresIIA/Proyecto-ORBON"><img alt="Original project source" src="https://img.shields.io/badge/Source%20code-116466?style=for-the-badge&amp;logo=github"></a>
  <a href="https://omarfloresiia.github.io/Proyecto-ORBON/"><img alt="Open the public application" src="https://img.shields.io/badge/Public%20application-116466?style=for-the-badge"></a>
  <a href="https://youtu.be/AUEYb0LRWOY"><img alt="Watch the original project demo on YouTube" src="https://img.shields.io/badge/YouTube%20demo-116466?style=for-the-badge&amp;logo=youtube"></a>
</p>

[Team contributions](https://github.com/OmarFloresIIA/Proyecto-ORBON/commits/main) · [GitHub Pages](https://omarfloresiia.github.io/Proyecto-ORBON/)

#### Demo video

[![Original project demo video thumbnail](propio/docs/img/parcial-3/miniatura-video.png)](https://youtu.be/AUEYb0LRWOY)

[Watch the ORBON project demo on YouTube](https://youtu.be/AUEYb0LRWOY)

### Assigned project · Municipal Public Works Lakehouse (`PublicMunicipalWorks_IJCOPI`)

On top of the updated IJCOPI dimensional warehouse and Flask API (`PublicMunicipalWorks_IJCOPI`), the team implemented and verified two improvements with measurable before-and-after results:
1. **INPC Inflation Adjustment for C1 Cost Anomalies ([`360f86a`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/360f86abb48ab69d18a0b631175ca0651784ccbf)):** Added the official INEGI INPC 2020–2025 catalog (`warehouse.dim_inpc`) and additive view `warehouse.v_anomalias_c1_inpc` to deflate nominal costs to constant 2025 MXN before computing `|z-score| > 3` by work type, removing **15 inflation-induced false positives in 2025** and surfacing **5 real anomalies in 2024**.
2. **Validated Pagination on `GET /api/public/obras` ([`df29e66`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/df29e66bd9d15971515cab958ab9b9dace2d6a91)):** Added strict `limit` (default `50`, max `200`) and `offset` pagination with parameterized queries and `400 Bad Request` rejection on invalid/injection inputs, reducing median response time by **-93.8%** (`773.73 ms` → `47.91 ms`) and payload size by **-96.0%** (`744.75 KB` → `29.72 KB`).

<p>
  <a href="principal/README.md#partial-3"><img alt="Assigned project details" src="https://img.shields.io/badge/Project%20details-6F1D46?style=for-the-badge"></a>
  <a href="https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI"><img alt="Assigned project fork" src="https://img.shields.io/badge/Fork-116466?style=for-the-badge&amp;logo=github"></a>
  <a href="https://gabrielhuav.github.io/PublicMunicipalWorks_IJCOPI/"><img alt="Open the assigned project in GitHub Pages" src="https://img.shields.io/badge/GitHub%20Pages-116466?style=for-the-badge"></a>
  <a href="https://youtu.be/qhwYLW99vjY"><img alt="Watch the assigned project demo on YouTube" src="https://img.shields.io/badge/YouTube%20demo-116466?style=for-the-badge&amp;logo=youtube"></a>
</p>

[Team contributions](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commits/main)

#### Demo video

[![Assigned project demo video thumbnail](principal/docs/img/parcial-3/miniatura-video.png)](https://youtu.be/qhwYLW99vjY)

[Watch the assigned project demo on YouTube](https://youtu.be/qhwYLW99vjY)

### Gallery · Partial 3

| Original project · 5 distinct captures | Assigned project · 2 implemented improvements |
| --- | --- |
| [![Final public application](propio/docs/img/parcial-3/01-inicio.jpg)](propio/docs/img/parcial-3/01-inicio.jpg)<br>1. Public entry screen (`En línea`, KPIs `83 / 500 / 452`) | [![Improvement 1 INPC C1](principal/docs/img/parcial-3/mejora-01.jpg)](principal/docs/img/parcial-3/mejora-01.jpg)<br>Improvement 1: INEGI INPC 2020–2025 catalog & C1 before/after comparison · [Commit `360f86a`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/360f86abb48ab69d18a0b631175ca0651784ccbf) |
| [![Order tracking](propio/docs/img/parcial-3/02-pedidos.jpg)](propio/docs/img/parcial-3/02-pedidos.jpg)<br>2. Main operation: Order & shipment tracking | [![Improvement 2 API pagination](principal/docs/img/parcial-3/mejora-02.jpg)](principal/docs/img/parcial-3/mejora-02.jpg)<br>Improvement 2: Validated pagination (`-93.8%` latency, `-96.0%` payload) · [Commit `df29e66`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/df29e66bd9d15971515cab958ab9b9dace2d6a91) |
| [![Client directory](propio/docs/img/parcial-3/03-clientes.png)](propio/docs/img/parcial-3/03-clientes.png)<br>3. Client directory (national & export clients) | |
| [![Registration in final application](propio/docs/img/parcial-3/04-registro.png)](propio/docs/img/parcial-3/04-registro.png)<br>4. New client registration saved (`#42`, counter `84`) | |
| [![Diagrams and documentation](propio/docs/img/parcial-3/05-diagramas.jpg)](propio/docs/img/parcial-3/05-diagramas.jpg)<br>5. Integrated ER/EER/Relational diagrams & DDL access | |
