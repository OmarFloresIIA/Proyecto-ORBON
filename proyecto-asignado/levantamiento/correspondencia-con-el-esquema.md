# Ejercicio 5. Modelo Conceptual (EER) y Correspondencia con el Esquema — Proyecto "Obra Pública Municipal"

## 0. Diagramas de Referencia

### A. Modelo Conceptual — Diagrama Entidad-Relación Extendido (EER)

![Modelo Conceptual EER - Obra Pública Municipal](../diagramas/Modelo-Entidad-Relacion-Extendido.png)

*Fuente: Modelo conceptual EER del dominio **Obra Pública Municipal** ([Modelo-Entidad-Relacion-Extendido.png](../diagramas/Modelo-Entidad-Relacion-Extendido.png)).*

### B. Modelo Relacional Operacional (Ingeniería Inversa del DDL Publicado)

![Modelo Relacional - Obra Pública Municipal](../diagramas/Modelo-Relacional.png)

*Fuente: Diagrama relacional obtenido en DrawSQL a partir del archivo [`db/DDLBASEObPub.sql`](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH/blob/TestDefinitivo/db/DDLBASEObPub.sql) en el [**fork del equipo**](https://github.com/OmarFloresIIA/PublicMunicipalWorks_DWH) (rama `TestDefinitivo`, [Modelo-Relacional.png](../diagramas/Modelo-Relacional.png)).*

---

## 1. Identificación de Jerarquías, Agregación y Dependencias en el Modelo Conceptual (EER)

### A. Jerarquías de Especialización / Herencia (Notación EER)

El modelo conceptual EER define **tres jerarquías de especialización disjunta (`d`)**:

1. **`USUARIO` $\to$ `{CIUDADANO, SERVIDOR_PÚBLICO}` (disjunta `d`):**
   * **Superclase `USUARIO`:** atributos comunes `id_usuario` (PK), `nombre_completo`, `CURP`, `correo`, `teléfono`.
   * **Subclase `CIUDADANO`:** participa en `RESIDE_EN` (con `COMUNIDAD`), `REGISTRA` y `VOTA` (sobre `PROPUESTA`).
   * **Subclase `SERVIDOR_PÚBLICO`:** extiende con `num_empleado` y `área_adscripción`.
   * **Justificación:** Tanto ciudadanos como servidores públicos comparten identidad y datos de contacto, pero desempeñan roles mutuamente excluyentes dentro de la plataforma de participación y gestión de obras.
2. **`SERVIDOR_PÚBLICO` $\to$ `{DIRECTOR, SUPERVISOR}` (disjunta `d`):**
   * **Subclase `DIRECTOR`:** atributo específico `fecha_cargo`.
   * **Subclase `SUPERVISOR`:** atributos específicos `cédula_profesional` y `max_obras`.
   * **Nota de implementación:** En el esquema relacional (`db/DDLBASEObPub.sql`), la tabla `personal` actúa como supertipo de servidores públicos (`rol` con `CHECK` en `Supervisor`, `Director`, `Secretario`, `Proyectista`), y únicamente `supervisor` (con `telefono`) y la ampliación operacional `proyectista` (con `empresa` e `id_constructora`) se implementan como tablas de subtipo con PK/FK compartida (`codigo_personal`).
3. **`OBRA` $\to$ `{VIAL, EDIFICACIÓN, HIDRÁULICA}` (disjunta `d`):**
   * **Superclase `OBRA`:** `num_expediente` (PK), `nombre`, `fecha_inicio`, `fecha_término_prog`, `estado`, `monto_contratado`.
   * **Subclase `VIAL`:** `longitud_km`, `tipo_pavimento`.
   * **Subclase `EDIFICACIÓN`:** `superficie`, `num_niveles`.
   * **Subclase `HIDRÁULICA`:** `tipo_red`, `gasto_diseño_Ls`.
   * **Justificación:** Cada obra pública pertenece a una categoría técnica específica con atributos propios de ingeniería que no aplican a las demás categorías.

### B. Agregación en el Modelo Conceptual (EER)

* **Agregación `(SUPERVISOR — ASIGNADO_A — OBRA)` vinculada con `REPORTE_AVANCE` mediante `GENERA`:**
  Los reportes de avance no los genera un supervisor aislado ni una obra por sí sola, sino la **asignación activa de un supervisor a una obra específica**. En el esquema relacional esto se traduce en `informes`, que lleva llaves foráneas tanto a `obra(id_obra)` como a `supervisor(codigo_personal)`.

### C. Dependencia de Existencia vs. Entidades Débiles

* En el **modelo conceptual EER**, `EVIDENCIA` aparece modelada con identificador propio (`id_evidencia`) asociada a `REPORTE_AVANCE` mediante `ADJUNTA` (no se representa con rectángulo doble ni relación identificadora doble).
* En el **esquema relacional operacional**, tablas como `imagenes_informe` (FK a `informes`), `costos` (FK a `presupuesto_obra`), `firmantes` (FK a `acta_entrega`) y `votos_propuestas` (FK a `pobladores` y `propuestas_obras`) presentan **dependencia de existencia** respecto a sus tablas padre (carecen de sentido en el dominio sin el registro que las origina), aunque todas poseen clave primaria propia (`id_imagen`, `id_gasto`, `id_firmante`, `id`), por lo que técnicamente son entidades dependientes por referencia y no entidades débiles por identificación con clave parcial compuesta.

---

## 2. Tabla de Correspondencia: Modelo Conceptual (EER) vs. Esquema Relacional y Data Warehouse Publicado

| Concepto en el Modelo Conceptual (EER) | Tabla(s) en el Esquema Relacional (`db/DDLBASEObPub.sql`) | Tabla(s) en el Data Warehouse (`ESQUEMA DEL DATA WAREHOUSE.sql`) | Información que se Agrega o Modifica | Información que se Pierde respecto al EER |
| :--- | :--- | :--- | :--- | :--- |
| **`USUARIO`**, **`CIUDADANO`** *(especialización disjunta `d`)* | `pobladores` *(sin tabla supertipo `usuario`)* | `dim_poblador` *(SCD Tipo 1)* | Se agregan credenciales (`username`, `password_hash`), marca `creado_en` y clave sustituta `poblador_key` en el DWH; `nombre_completo` se descompone en `nombre` y `apellidos`. | Se pierde la superclase unificada `USUARIO` y los atributos conceptuales `correo` y `teléfono` del ciudadano; `comunidad` queda como texto libre en lugar de FK a `COMUNIDAD`. |
| **`SERVIDOR_PÚBLICO`**, **`DIRECTOR`**, **`SUPERVISOR`** *(jerarquía `d`)* | `personal`, `supervisor`, `proyectista` | `dim_personal` *(SCD Tipo 2)* | Se agrega `rol` (`Supervisor`, `Director`, `Secretario`, `Proyectista`), la tabla operacional `proyectista` (`empresa`, `id_constructora`), `telefono` en `supervisor` y banderas/versiones históricas SCD Tipo 2 en `dim_personal`. | No existe tabla `director` ni el atributo `fecha_cargo`; se omiten `área_adscripción`, `cédula_profesional` y `max_obras` de `SUPERVISOR`. |
| **`COMUNIDAD`** y relaciones **`RESIDE_EN`** / **`SE_EJECUTA_EN`** | `region` *(referenciada por `obra.id_region`)* | `dim_region` *(SCD Tipo 2)* | Se detalla la jerarquía administrativa local (`comunidad`, `barrio`, `colonia`) con trazabilidad histórica SCD Tipo 2 (`region_key`). | Se pierden `clave_comunidad`, `num_habitantes` y las coordenadas geográficas (`latitud`, `longitud`); `RESIDE_EN` no se modela como FK desde `pobladores`. |
| **`PROPUESTA`** y relaciones **`REGISTRA`**, **`VOTA`**, **`BENEFICIA`** | `propuestas_obras`, `votos_propuestas` | `dim_propuesta` *(SCD Tipo 1)*, `fact_eventos_auditoria` | Se agregan `anio_convocatoria`, `pros_comunidad`, `descripcion_beneficiados`, `periodo_voto` y registro analítico de votos/eventos en la tabla de hechos. | Se omite `folio_presupuesto` de `PROPUESTA` y la relación explícita `BENEFICIA` hacia `COMUNIDAD` (queda texto `region`); `votos_propuestas` no impone `UNIQUE(poblador_id, propuesta_id, periodo_voto)`. |
| **`OBRA`** y subtipos **`VIAL`**, **`EDIFICACIÓN`**, **`HIDRÁULICA`** *(jerarquía `d`)* | `obra` *(tabla única sin subtipos ni discriminador)* | `dim_obra` *(SCD Tipo 2)*, `fact_obra_mensual`, `fact_eventos_auditoria` | Se añaden `etapa`, `beneficiarios`, `estado` booleano, claves sustitutas (`obra_key`), versiones SCD Tipo 2 y *snapshots* mensuales (`fact_obra_mensual`) con días de retraso y saldos. | Se pierden por completo las tres subclases (`VIAL`, `EDIFICACIÓN`, `HIDRÁULICA`) y sus atributos técnicos (`longitud_km`, `tipo_pavimento`, `superficie`, `num_niveles`, `tipo_red`, `gasto_diseño_Ls`); `monto_contratado` pasa a `presupuesto_obra`. |
| **`CONTRATISTA`** y relación **`ADJUDICA`** | `constructora`, `opcion_seleccion` | `dim_constructora` *(SCD Tipo 2)*, `fact_eventos_auditoria` | Se añade `tipo_ejecutor`, la evaluación de licitantes en `opcion_seleccion` (`aprobado`, `razones_decision`) y el historial SCD Tipo 2 en `dim_constructora`. | Se pierden `domicilio` y `teléfono` de `CONTRATISTA`; además `opcion_seleccion.constructora` es texto libre sin FK hacia `constructora`. |
| **`FUENTE`** y relación M:N **`FINANCIA`** | `fuente_presupuestaria`, `financia` *(PK compuesta)* | `dim_fuente` *(SCD Tipo 1)*, `fact_eventos_auditoria` | Se clasifica cada fuente por `grado_nivel` y `programa` (FAIS, FORTAMUN, etc.) para resúmenes presupuestarios en el DWH. | Se pierden los atributos propios de la relación `FINANCIA` visibles en el EER: `fecha_oficio` y `monto_asignado`. |
| **`REPORTE_AVANCE`** y agregación **`GENERA`** | `informes` *(FK a `obra` y `supervisor`)* | `fact_eventos_auditoria`, `fact_obra_mensual` | Se separa el avance en dos métricas validadas con `CHECK` (0–100): `porcentaje_avance_fisico` y `porcentaje_avance_presupuestario`, más `doc_infome`, `ano_infor` y `mes`. | No se almacena directamente `monto_ejercido` ni `fecha` exacta como columna única en `informes` (se guarda año y mes). |
| **`EVIDENCIA`** y relación **`ADJUNTA`** | `imagenes_informe` *(PK UUID, FK a `informes`)* | Referenciada mediante métricas y banderas de evidencia en `fact_eventos_auditoria` y conteos en `fact_obra_mensual` | Se incorporan metadatos de almacenamiento en la nube (`ruta_r2`, `url_publica`, `tipo_mime`, `fecha_subida`). | En el DWH no existe una dimensión exclusiva de archivos multimedia: se resumen conteos y referencias de auditoría. |
| *(Ampliaciones operacionales y analíticas sin entidad explícita en el EER)* | `presupuesto_obra`, `costos`, `acta_entrega`, `firmantes`, `permisos` | `dim_presupuesto` *(SCD Tipo 2)*, `dim_tiempo` *(Tipo 0)*, `dim_tipo_evento` *(Tipo 0)* | Amplían el control financiero (presupuesto 1:1 con obra y desglose de `costos`), jurídico (`permisos`, `acta_entrega`, `firmantes`) y temporal/analítico (`dim_tiempo`, `dim_tipo_evento`). | No hay pérdida conceptual; representan detalles operativos y dimensionales incorporados durante el diseño físico y analítico. |
