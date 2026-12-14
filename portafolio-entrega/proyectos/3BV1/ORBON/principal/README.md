# Assigned project · Municipal Public Works DWH & Lakehouse (`PublicMunicipalWorks_IJCOPI`)

## Run and verify

- **Tested environment.** PostgreSQL 16/17 (Docker Compose container `obras-publicas-db-1`, database `obras_publicas`, user `obras`) and Flask API container (`obras-publicas-api-1`, port `5000`).
- **Setup & verification of Partial 3 improvements:**
  ```powershell
  git clone https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI.git
  cd PublicMunicipalWorks_IJCOPI

  # Start PostgreSQL and seed the dimensional warehouse:
  docker compose -f docker/compose.yml up -d db
  docker compose -f docker/compose.yml --profile tools run --rm seed

  # Improvement 1: Apply INEGI INPC catalog & run before/after C1 comparison:
  Get-Content -Raw "db\arquitectura\INPC_Y_C1_REAL.sql" | docker exec -i obras-publicas-db-1 psql -v ON_ERROR_STOP=1 -U obras -d obras_publicas
  Get-Content -Raw "lakehouse\consultas\09_comparativa_c1_inpc.pg.sql" | docker exec -i obras-publicas-db-1 psql -v ON_ERROR_STOP=1 -U obras -d obras_publicas

  # Improvement 2: Start API and test validated pagination on GET /api/public/obras:
  docker compose -f docker/compose.yml up -d api
  curl "http://localhost:5000/api/public/obras?limit=50&offset=0"
  curl "http://localhost:5000/api/public/obras?limit=50&offset=50"
  ```
- **Submitted revision.** Fork: [OmarFloresIIA/PublicMunicipalWorks_IJCOPI (`main`, commit `df29e66`)](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/tree/df29e66bd9d15971515cab958ab9b9dace2d6a91) · Upstream: [gabrielhuav/PublicMunicipalWorks_IJCOPI (`main`, commit `5e38d47`)](https://github.com/gabrielhuav/PublicMunicipalWorks_IJCOPI/tree/5e38d47).
- **Public demo.** [GitHub Pages (upstream static map)](https://gabrielhuav.github.io/PublicMunicipalWorks_IJCOPI/).

<p>
  <a href="#partial-1"><img alt="See Partial 1" src="https://img.shields.io/badge/Partial%201-6F1D46?style=for-the-badge"></a>
  <a href="#partial-2"><img alt="See Partial 2" src="https://img.shields.io/badge/Partial%202-6F1D46?style=for-the-badge"></a>
  <a href="#partial-3"><img alt="See Partial 3" src="https://img.shields.io/badge/Partial%203-6F1D46?style=for-the-badge"></a>
  <a href="../README.md"><img alt="Back to the portfolio" src="https://img.shields.io/badge/Portfolio-116466?style=for-the-badge"></a>
</p>

## Partial 1

- **Download.** Original repository: [gabrielhuav/PublicMunicipalWorks_DWH (`TestDefinitivo`)](https://github.com/gabrielhuav/PublicMunicipalWorks_DWH/tree/TestDefinitivo) · Team fork: [OmarFloresIIA/PublicMunicipalWorks_DWH (`TestDefinitivo`, base commit `7ecb6ea`)](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH/commit/7ecb6ea).
- **Original reading (APA 7):**
  > González Casiano, U., Maldonado Mejía, M. T., & Hurtado Avilés, G. (2026). *A dimensional data warehouse for geospatial monitoring of municipal public works, with an evolution path toward a lakehouse architecture*. Escuela Superior de Cómputo (ESCOM), Instituto Politécnico Nacional. [Paper_37_1.pdf](https://github.com/gabrielhuav/PublicMunicipalWorks_DWH/blob/TestDefinitivo/paper/Paper_37_1.pdf)
  - **Problem & data:** Municipal public works records in Temascaltepec (State of Mexico) are scattered across spreadsheets, hindering temporal traceability, anomaly detection, and citizen participation. The initial prototype used PostgreSQL with a star schema (2 fact tables + 10 dimensions, 5 of them SCD Type 2) and Cloudflare R2 for media, tested on synthetic data (1,247 works, \$127.4M MXN, 8,934 audit events). Summary: [Resumenes.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/investigacion/articulos-p2/Resumenes.md).
- **Reconstructed model.** [EER domain model & schema correspondence](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/levantamiento/correspondencia-con-el-esquema.md) · [Setup log](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/levantamiento/Levantamiento.md).

### Evidence for Partial 1

| Screenshot | What it verifies |
| --- | --- |
| [Article identification](docs/img/parcial-1/01-articulo-original.jpg) | Title, authors, and publication source |
| [Repository and revision](docs/img/parcial-1/02-repositorio-revision.jpg) | Repository location and reviewed revision |
| [Downloaded & running project](docs/img/parcial-1/03-carpeta-descargada.png) | Local project running in Docker (`compose.yml`) |
| [Schema & database tables](docs/img/parcial-1/04-fuente-datos-esquema.png) | Operational & warehouse tables corresponding to the article |

## Partial 2

- **Updated article (APA 7):**
  > Hurtado Avilés, G., González Casiano, U., Maldonado Mejía, M. T., & Zagal Flores, R. E. (2026). *From synthetic seeds to federal records: An extended dimensional data warehouse for municipal public works with a measured lakehouse layer* [Manuscript submitted to IJCOPI]. Escuela Superior de Cómputo, Instituto Politécnico Nacional. [Paper37_IJCOPI_v1_extendida.docx](https://github.com/gabrielhuav/PublicMunicipalWorks_IJCOPI/blob/main/paper/ijcopi/Paper37_IJCOPI_v1_extendida.docx)
  - **What changed vs. Partial 1:** Evolved from synthetic Temascaltepec data (1,247 works) to **9 verified official federal files** (SHCP 2020–2025, INEGI Censo 2020 & CNGMD 2023, CONEVAL 2020) loaded into a Bronze/Silver/Gold Lakehouse (SeaweedFS/S3 + Apache Iceberg + DuckDB) and **1,537,019 project-year records** in PostgreSQL without altering the original 34 tables; refined C1 per work type + C4 (precision `0.46 → 0.51`, recall `0.35 → 0.41`); and measured 7 paired queries between DuckDB and PostgreSQL. Full analysis: [resumen-articulo-extendido.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/docs/investigacion/articulos-p2/resumen-articulo-extendido.md).
- **Local forks/clones:** Verified for both team members (`@OmarFloresIIA` on Windows and `@oatbrend` on macOS).
- **Relational algebra and SQL (3 queries):** [consultas-asignado.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/consultas-asignado.md) (covers $\gamma$, $\text{⟕}$, $\bowtie$, $\sigma$, and $\pi$, with operator trees, runnable SQL, RelaX mini-group, and PostgreSQL results).
- **Dimensional normalization analysis:** [almacen-y-formas-normales.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/normalizacion/almacen-y-formas-normales.md) (documents 2FN/3FN status of dimensions, intentional denormalization in star-schema dimensions such as `dim_region` and `dim_obra` for OLAP query speed and SCD Type 2 history).
- **Proposed improvements:**
  1. **INPC Inflation Adjustment for C1:** Deflate nominal 2020–2025 amounts using official INEGI INPC before applying `|z-score| > 3` by work type to reduce inflation-driven false alerts in 2024–2025.
  2. **Pagination on `GET /api/public/obras`:** Add validated `limit` and `offset` parameters so the endpoint does not return all 1,247 records in a single ~745 KB payload.

### Evidence for Partial 2

| Screenshot | What it verifies |
| --- | --- |
| [Updated manuscript](docs/img/parcial-2/01-articulo-actualizado.jpg) | Extended IJCOPI manuscript (`Paper37_IJCOPI_v1_extendida`) |
| [Fork/clone of Omar Flores Olivares](docs/img/parcial-2/clon-OmarFloresIIA.jpg) | `OmarFloresIIA/PublicMunicipalWorks_IJCOPI` on Omar's PC |
| [Fork/clone of Brenda Roa Venegas](docs/img/parcial-2/clon-oatbrend.jpg) | `oatbrend/PublicMunicipalWorks_IJCOPI` on Brenda's Mac |
| [Query 1 result](docs/img/parcial-2/consulta-01.png) | $\gamma$: count of progress reports per public work (`public.informes`) |
| [Query 2 result](docs/img/parcial-2/consulta-02.png) | $\text{⟕}, \sigma, \pi, \bowtie, \gamma$: citizen proposals and votes by region |
| [Query 3 result](docs/img/parcial-2/consulta-03.jpg) | $\bowtie, \sigma, \pi$: high-priority audit alerts (`fact_eventos_auditoria`) |
| [Relational model](docs/img/parcial-2/modelo-o-normalizacion.png) | Operational relational schema used for normalization analysis |

## Partial 3

- **Implementation & before-and-after verification:** Full report in [mejoras-implementadas.md](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/mejoras-implementadas.md).
  1. **Improvement 1 — INEGI INPC 2020–2025 catalog & inflation-adjusted C1 view ([`360f86a`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/360f86abb48ab69d18a0b631175ca0651784ccbf)):**
     - **Files:** `db/arquitectura/INPC_Y_C1_REAL.sql`, `lakehouse/consultas/09_comparativa_c1_inpc.pg.sql`, `docker/compose.yml`.
     - **Before vs. After (29,928 rows):** C1 alerts changed from **658 nominal** (`63` in 2024, `595` in 2025) to **648 real 2025 MXN** (`68` in 2024, `580` in 2025) — removing **15 inflation false positives in 2025** and uncovering **5 real anomalies in 2024** without modifying `warehouse.v_anomalias_deteccion`.
  2. **Improvement 2 — Validated pagination (`limit`, `offset`) in `GET /api/public/obras` ([`df29e66`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/df29e66bd9d15971515cab958ab9b9dace2d6a91)):**
     - **Files:** `backend/routes/public.py`.
     - **Before vs. After (5-run median):** Response time dropped from **773.73 ms** (`1,247` rows, **744.75 KB**) to **47.91 ms (-93.8%)** (`50` rows, **29.72 KB, -96.0%**). Invalid and SQL-injection payloads (`limit=0`, `limit=50;DROP TABLE obra`) are cleanly rejected with `400 Bad Request`.
- **Demo.** [YouTube demo video — Municipal Public Works (`IJCOPI`)](https://youtu.be/qhwYLW99vjY).

### Evidence for Partial 3

| Proposed improvement | Implementation | Screenshot | Verification |
| --- | --- | --- | --- |
| INPC inflation adjustment for C1 cost anomaly rule | [Commit `360f86a`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/360f86abb48ab69d18a0b631175ca0651784ccbf) | [INPC & C1 before/after](docs/img/parcial-3/mejora-01.jpg) | [Before-and-after report](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/mejoras-implementadas.md#2-mejora-1--ajuste-por-inflaci%C3%B3n-inpc-20202025-en-el-criterio-de-costo-c1) |
| Validated pagination (`limit`/`offset`) on `GET /api/public/obras` | [Commit `df29e66`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commit/df29e66bd9d15971515cab958ab9b9dace2d6a91) | [Paginated API & SQLi validation](docs/img/parcial-3/mejora-02.jpg) | [Before-and-after report](https://github.com/OmarFloresIIA/Proyecto-ORBON/blob/main/proyecto-asignado/mejoras-implementadas.md#3-mejora-2--paginaci%C3%B3n-segura-limit-y-offset-en-get-apipublicobras) |

## Contributions and credits

| Team member | Contribution | Evidence |
| --- | --- | --- |
| Brenda Roa Venegas | Original & updated article analysis, EER/schema correspondence, dimensional normalization analysis, improvement design | [Commits](https://github.com/OmarFloresIIA/Proyecto-ORBON/commits/main) |
| Omar Flores Olivares | Docker DWH setup, relational algebra SQL execution, implementation and before/after verification of both Partial 3 improvements | [Fork commits](https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI/commits/main) |

**Credits & Generative AI Disclosure:** Original dimensional warehouse and IJCOPI lakehouse by Gabriel Hurtado Avilés, Uriel González Casiano, Marco Tulio Maldonado Mejía, and Roberto Eswart Zagal Flores (ESCOM — IPN, MIT License). Official federal datasets from SHCP, INEGI (Censo 2020, CNGMD 2023, INPC 2020–2025), and CONEVAL. Generative AI tools were used as technical support; all SQL scripts, API changes, and before-and-after measurements were executed and verified locally in Docker.
