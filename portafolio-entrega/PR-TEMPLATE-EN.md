# Pull Request Title & Description (English — Ready to Paste)

## Title
`Add 3BV1 ORBON portfolio (Original: ERGON Industrial Sales, Assigned: Municipal Public Works IJCOPI)`

## Description
```markdown
## Summary
This pull request submits the complete 3-partial Databases portfolio for team **ORBON** (Group **3BV1**, IPN — ESCOM) under `proyectos/3BV1/ORBON/`:

1. **Original Project — ORBON (ERGON Industrial Sales):**
   - Normalized 10-table PostgreSQL 17 schema (3FN/BCNF) with ER, EER, and final relational model aligned 1:1 with migrations `000`–`003`.
   - Public web application deployed on GitHub Pages (`https://omarfloresiia.github.io/Proyecto-ORBON/`) connected via ngrok HTTPS tunnel to a local Python/Flask 3.1.0 API (`usuario_app` least-privilege role, parameterized queries) and PostgreSQL 17 in Docker (`pg-ventas-expo`).
   - Full evidence across Partials 1, 2, and 3, including live registration (`client #42`), SQL `SELECT` verification, deployment architecture diagram, and Practices 1–8 (normalization & 13 RelaX/SQL queries).

2. **Assigned Project — Municipal Public Works DWH & Lakehouse (`PublicMunicipalWorks_IJCOPI`):**
   - Partial 1 & 2 reading, EER/schema correspondence, updated IJCOPI extended manuscript comparison, local forks/clones for both team members, 3 relational algebra queries with operator trees and SQL results, and dimensional normalization analysis.
   - **Partial 3 Implemented & Verified Improvements** (fork `OmarFloresIIA/PublicMunicipalWorks_IJCOPI`):
     - **Improvement 1 (`360f86a`):** Official INEGI INPC 2020–2025 catalog (`warehouse.dim_inpc`) and additive view `warehouse.v_anomalias_c1_inpc` to deflate nominal amounts to constant 2025 MXN before evaluating C1 (`|z-score| > 3` by work type), removing 15 inflation-induced false positives in 2025 and uncovering 5 real anomalies in 2024.
     - **Improvement 2 (`df29e66`):** Validated pagination (`limit` and `offset`) in `GET /api/public/obras` with parameterized queries and `400 Bad Request` input validation, cutting median latency by **-93.8%** (`773.73 ms` → `47.91 ms`) and payload size by **-96.0%** (`744.75 KB` → `29.72 KB`).

## How to Test
- **Original Project (ORBON):**
  - Open `https://omarfloresiia.github.io/Proyecto-ORBON/` for the landing page, diagrams, and web UI.
  - Local reproduction: `cd backend-orbon` and run `.\iniciar.ps1` (Windows) or `bash iniciar.sh` (macOS/Linux).
- **Assigned Project (`PublicMunicipalWorks_IJCOPI`):**
  - Clone `https://github.com/OmarFloresIIA/PublicMunicipalWorks_IJCOPI`, start Docker (`docker compose -f docker/compose.yml up -d db api`), seed (`--profile tools run --rm seed`), run `lakehouse/consultas/09_comparativa_c1_inpc.pg.sql` in `psql`, and query `http://localhost:5000/api/public/obras?limit=50&offset=0`.

## Demo Videos
- **Original Project (ORBON):** https://youtu.be/AUEYb0LRWOY
- **Assigned Project (`PublicMunicipalWorks_IJCOPI`):** https://youtu.be/qhwYLW99vjY

## Team Contributions
- **Brenda Roa Venegas (`@oatbrend`):** Domain & referential constraints, role permissions, `sucursal` normalization, RelaX verification, macOS backend/ngrok deployment, article analysis, and improvement proposals.
- **Omar Flores Olivares (`@OmarFloresIIA`):** Docker PostgreSQL 17 setup, migrations `000`–`003`, `COPY` loader, `producto` normalization, landing page & GitHub Pages deployment, assigned DWH setup, relational algebra queries, and implementation/verification of both Partial 3 improvements.

## Checklist
- [x] Portfolio placed in `proyectos/3BV1/ORBON/` following `plantillas/`
- [x] Both project sheets (`propio/README.md` and `principal/README.md`) linked with Partial 1, 2, and 3 evidence
- [x] No credentials, `.env` files, or secrets included
- [x] YouTube demo links added and verified accessible to anyone with the link
```
