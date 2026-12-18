# 🗺️ Mapa de estudio — dbt Analytics Engineering Certification

**Examen objetivo:** abril 2027 · **Inicio:** 2026-12-17 · **Proyecto:** `ecommerce_dbt` (DuckDB + dbt Core 1.11 + dbt Cloud free)

> ✅ La ruta oficial confirma que la study guide vigente es la **v1.11** (misma serie que nuestro dbt Core 1.11). Los 8 temas de abajo siguen la estructura que conozco; **la lista exacta de dominios y pesos sale de esa guía** (<https://www.getdbt.com/dbt-certifications/analytics-engineer-certification-exam>). Pegá aquí su índice cuando lo tengas y ajusto el mapa.

**Cómo usar este archivo:** cada ítem es una tarea de proyecto. Cuando termines una fase → PR → merge a `main` → marcá `[x]` en el mismo PR. Cada fase es un branch `feat/NN-nombre`.

Leyenda: 📖 leer · 🛠️ practicar en el proyecto · 🧠 chequeo mental ("¿podría explicárselo a alguien?")

---

## 🎓 Ruta oficial de aprendizaje (learn.getdbt.com) — mapeada a las fases
`R` = Required (obligatorio para la ruta) · `E` = Elective (opcional, útil si tenés huecos). Como ya usás dbt, **hacé primero los R**, y de los E solo los que te cuesten.

| Milestone | Item | Tipo | Fase |
|---|---|---|---|
| 1 | Welcome video | R | — |
| 1 | dbt Fundamentals (Studio / VS Code) · 5 h | E | repaso, saltable |
| 1 | **Materialization Fundamentals** · 45 min | R | 1 |
| 1 | Refactoring SQL for Modularity · 3.5 h | E | 1 |
| 1 | Analyses and Seeds · 1 h | E | 1 |
| 1 | **Python Models** (video, 6 min) | R | 1 |
| 1 | **Grants** (video, 6 min) | R | 1 |
| 1 | Snapshots | E | 1 |
| 1 | **Incremental Models** · 1.5 h | R | 1 |
| 1 | Jinja, Macros, and Packages · 2 h | E | 1 |
| 2 | **dbt Mesh Introduction** (video, 1 min) | R | 4 |
| 2 | dbt Mesh (curso) | E | 4 |
| 2 | **Debug Errors** (video, 7 min) | R | 5 |
| 3 | **Advanced Testing** · 4 h | R | 2 |
| 3 | **Exposures** · 2 h | R | 3 |
| 3 | Unit Testing | E | 2 |
| 3 | **Understanding state** (video) | R | 7 |
| 3 | **dbt retry** (video) | R | 7 |
| 3 | **dbt Clone** (video) | R | 7 |
| 4 | Pro Tips for dbt Certifications (video) | E | 10 |
| 4 | **Study Guide v1.11** | E (léelo igual) | 0 / 10 |

Marcá acá lo que vayas completando:
- [ ] Materialization Fundamentals · [ ] Python Models · [ ] Grants · [ ] Incremental Models
- [ ] dbt Mesh Introduction · [ ] Debug Errors
- [ ] Advanced Testing · [ ] Exposures · [ ] Understanding state · [ ] dbt retry · [ ] dbt Clone
- [ ] Pro Tips · [ ] Study Guide v1.11 leída completa

**Cosas que la ruta marca como Required y no teníamos en el mapa:** *Python models*, *Grants* y *dbt Mesh* (intro). Las agregué a las fases 1 y 4. Python models con DuckDB funciona en dbt-duckdb, así que se puede practicar.

---

## Fase 0 — Setup (`chore/00-setup`)
- [x] Python venv + `dbt-core 1.11` + `dbt-duckdb` (Core 1.11.17, dbt-duckdb 1.12.0)
- [ ] Datos crudos sintéticos en DuckDB (`scripts/generate_raw_data.py`)
- [x] `dbt debug` OK (probado con Core y con Fusion en `course_jaffle_shop/`; falta el proyecto `ecommerce_dbt`)
- [x] Repo en GitHub (`gh auth login`, `gh repo create`) y primer push
- [ ] Cuenta dbt Cloud (Developer plan) — se conecta en Fase 8 (necesita warehouse en la nube, ver nota allí)
- [ ] 📖 Leer la study guide oficial completa y anotar dudas aquí

## Fase 1 — Topic 1: Developing dbt models (`feat/01-staging`, `feat/02-marts`)
Peso alto del examen. Es donde más vale practicar.
- [ ] 🛠️ `sources.yml` para `raw.*` y uso de `{{ source() }}`
- [ ] 🛠️ Capa **staging** (1:1 con source: renombrar, castear, limpiar; `price_cents → price`)
- [ ] 🛠️ Capa **intermediate** (ephemeral) — ej. `int_orders_payments_joined`
- [ ] 🛠️ Capa **marts**: `dim_customers`, `dim_products`, `fct_orders`, `fct_order_items`
- [ ] 🛠️ Materializaciones: view, table, ephemeral, **incremental** (`fct_orders` con `is_incremental()`), y entender **materialized view**
- [ ] 🛠️ Estrategias incrementales: `append`, `delete+insert`, `merge`, `insert_overwrite`, `microbatch` (**fct_orders ya usa delete+insert**; falta probar el resto y `--full-refresh`) (qué soporta cada adapter; `unique_key`, `on_schema_change`, `--full-refresh`)
- [ ] 🛠️ Jinja: `set`, `if`, `for`, `ref/source/var/env_var/target`, whitespace control
- [ ] 🛠️ **Macros** propias (✔ `cents_to_dollars`; falta una que genere SQL, ej. pivot de payment methods) (ej. `cents_to_dollars`) y macros que generan SQL (`pivot` por payment method)
- [ ] 🛠️ **Packages**: `dbt_utils` (`packages.yml`, `dbt deps`, `generate_surrogate_key`, `date_spine`, `star`)
- [ ] 🛠️ **Seeds** (ej. `country_codes.csv`) y cuándo NO usarlos
- [ ] 🛠️ **Snapshots**: SCD2 de `customers` y/o `products` (estrategias `timestamp` vs `check`; `dbt_valid_from/to`)
- [ ] 🛠️ **Hooks** (`pre-hook`, `post-hook`, `on-run-start/end`)
- [ ] 🛠️ **Grants** (`config: grants:` en models/seeds/snapshots; qué pasa en cada materialización; DuckDB no tiene roles → leer docs y simular con `post-hook`/`+grants` y mirar el SQL compilado)
- [ ] 🛠️ **Python models** (`def model(dbt, session)`, `dbt.ref/source`, `dbt.config`; cuándo conviene sobre SQL; adapters que lo soportan)
- [ ] 🛠️ **Analyses** (`analyses/`, `dbt compile`)
- [ ] 🛠️ Configs: jerarquía de precedencia (`dbt_project.yml` < properties `.yml` < `config()` en SQL), `+tags`, `+schema`, `generate_schema_name`
- [ ] 🛠️ Comandos: `run`, `build`, `compile`, `show`, `seed`, `snapshot`, `ls`, `clean`, `parse`
- [ ] 🛠️ **Selección de nodos**: `+`, `@`, `tag:`, `path:`, `config:`, `--exclude`, `--select a,b` (intersección) vs `a b` (unión), `selectors.yml`
- [ ] 🛠️ Project structure y convenciones de nombres (`stg_`, `int_`, `fct_`, `dim_`)
- [ ] 📖 Docs: *Best practices → How we structure our dbt projects*
- [ ] 🧠 ¿Cuándo uso ephemeral vs view vs table vs incremental?

## Fase 2 — Topic 5: Tests (`feat/03-tests`)
- [ ] 🛠️ Generic tests: `unique`, `not_null`, `accepted_values`, `relationships` en staging y marts
- [ ] 🛠️ Los tests *deberían fallar* con la suciedad sembrada (`orders.user_id=99999`, emails en mayúsculas) → investigarlo (también sirve para Topic 3)
- [ ] 🛠️ **Singular tests** (`tests/*.sql`): ej. `payments >= 0`, `order total = sum(items)`
- [ ] 🛠️ **Custom generic tests** (`{% test %}` en `macros/`)
- [ ] 🛠️ **Unit tests** (YAML `unit_tests:` con `given/expect`; sobre lógica de transformación)
- [ ] 🛠️ Config de tests: `severity`, `warn_if/error_if`, `where`, `limit`, `store_failures`, `--store-failures`
- [ ] 🛠️ Tests de `dbt_utils` / `dbt_expectations`
- [ ] 🛠️ **Source freshness** (`loaded_at_field`, `warn_after/error_after`, `dbt source freshness`)
- [ ] 🛠️ `dbt test --select` por modelo, por tipo (`test_type:unit`, `test_type:generic`), `dbt build` y su orden DAG
- [ ] 🧠 Diferencia test de datos vs unit test; qué pasa con descendientes cuando un test falla en `build`

## Fase 3 — Topic 6: Documentación (`feat/04-docs`)
- [ ] 🛠️ Descripciones de modelos y columnas en YAML
- [ ] 🛠️ **Doc blocks** (`{% docs %}` en `.md`, `doc()`)
- [ ] 🛠️ `dbt docs generate` / `dbt docs serve`, navegar lineage y catálogo
- [ ] 🛠️ **Exposures** (dashboard ficticio que consume `fct_orders`)
- [ ] 🛠️ `meta`, `tags`, `persist_docs`
- [ ] 🛠️ `overview.md` custom del proyecto
- [ ] 🧠 ¿Qué artefactos produce `docs generate`? (`catalog.json`, `manifest.json`)

## Fase 4 — Topic 2: Model governance (`feat/05-governance`)
- [ ] 🛠️ **Groups** y **access** (`public` / `protected` / `private`) — marts públicos, staging privados
- [ ] 📖 Ver *dbt Mesh Introduction* (1 min) para saber qué parte entra al examen
- [ ] 🛠️ **Model contracts** (`contract: {enforced: true}`, `data_type`, constraints)
- [ ] 🛠️ **Constraints** (`not_null`, `primary_key`, etc.) y qué adapters los aplican de verdad
- [ ] 🛠️ **Model versions** (`versions:`, `latest_version`, `ref('m', v=1)`, `deprecation_date`)
- [ ] 🛠️ Provocar y entender los errores de acceso/contract
- [ ] 📖 Docs: *Govern → Model access / contracts / versions / dbt Mesh (conceptos)*
- [ ] 🧠 ¿Cuándo versionar un modelo vs. cambiarlo directamente?

## Fase 5 — Topic 3: Debugging (`feat/06-debugging`)
Ejercicio: **romper cosas a propósito** y resolverlas, documentando en `docs/debugging-log.md`.
- [ ] 🛠️ Error de compilación Jinja / `ref` inexistente / dependencia circular
- [ ] 🛠️ Error de SQL en el warehouse → leer `target/compiled/` vs `target/run/`
- [ ] 🛠️ Leer `logs/dbt.log` y `target/run_results.json`
- [ ] 🛠️ Test fallando → `store_failures` / correr la query compilada del test
- [ ] 🛠️ Problemas de configuración: `dbt debug`, `profiles.yml`, `dbt_project.yml` mal
- [ ] 🛠️ Resultados erróneos (duplicados por fan-out en joins, granularidad)
- [ ] 🛠️ Flags útiles: `--debug`, `--log-level`, `--fail-fast`, `dbt show`, `dbt compile --inline`
- [ ] 🧠 ¿Dónde mira dbt los macros/paquetes y cómo se resuelve un `ref`?

## Fase 6 — Topic 7: Dependencias externas (`feat/07-external-deps`)
- [ ] 🛠️ Sources con freshness y `loaded_at_field` (ver Fase 2)
- [ ] 🛠️ Packages desde hub, git y local; `packages.yml`, `package-lock.yml`, versiones
- [ ] 🛠️ Sobrescribir macros de paquetes (`dispatch`, `macro_namespace`)
- [ ] 🛠️ Exposures (ver Fase 3)
- [ ] 🛠️ Variables y `env_var()` (`DBT_ENV_SECRET_`)
- [ ] 🛠️ **Cross-project ref** / dbt Mesh (conceptual: requiere Cloud Enterprise)
- [ ] 🧠 ¿Cuándo es source vs seed vs ref?

## Fase 7 — Topic 8: State (`feat/08-state`)
- [ ] 🛠️ Generar artefactos: `manifest.json`, `run_results.json`, `catalog.json`, `sources.json`
- [ ] 🛠️ Guardar un `manifest` de "prod" en `./prod-state/` y probar `--state`
- [ ] 🛠️ `state:modified`, `state:modified+`, `state:new`
- [ ] 🛠️ `--defer` / `--favor-state` — correr un modelo en dev apoyándose en prod
- [ ] 🛠️ `result:error`, `result:fail`, `source_status:fresher+`
- [ ] 🛠️ `dbt retry`, `dbt clone`
- [ ] 🧠 ¿Qué compara `state:modified`? ¿Qué cambios cuentan?

## Fase 8 — Topic 4: Gestión de pipelines / Deploy (`feat/09-ci-cd`)
- [ ] 🛠️ **Git workflow**: branches, PRs, merge a `main` (ya lo estás haciendo 😉)
- [ ] 🛠️ **GitHub Actions**: CI que corre `dbt build --select state:modified+ --defer` en cada PR
- [ ] 🛠️ **Environments** dev/prod (`targets` en `profiles.yml`); en Cloud: development vs deployment
- [ ] 🛠️ dbt Cloud: IDE, conexión a repo, **Jobs** (deploy, CI, merge job), schedules, triggers, notificaciones
- [ ] 🛠️ **Slim CI**, deferral en Cloud, `dbt build` vs run+test
- [ ] 🛠️ Estrategia de scheduling y `--full-refresh` en incrementales
- [ ] 📖 Docs: *Deploy → Deploy jobs, CI jobs, Continuous integration, Job commands*
- [ ] 🧠 Diferencia entre deploy job, CI job y merge job

> **Nota sobre dbt Cloud:** el plan free se conecta a un warehouse en la nube, no a DuckDB local. Opciones: (a) Snowflake trial/BigQuery solo para esta fase y copiar el proyecto; (b) explorar Cloud con el proyecto de ejemplo que trae. Lo decidimos al llegar a esta fase.

## Fase 9 — Extras que aparecen en el examen
- [ ] 📖/🛠️ Semantic Layer / **MetricFlow**: `semantic_models`, `metrics` (verificar si la guía vigente lo incluye)
- [ ] 📖 Conceptos de data modeling (Kimball: facts/dims, grain, SCD, normalización)
- [ ] 📖 SQL de repaso: window functions, CTEs, `QUALIFY`, joins y fan-out
- [ ] 📖 dbt Explorer, Cloud CLI, Canvas (vistas de alto nivel)

## Fase 10 — Preparación final (3 últimas semanas)
- [ ] Hacer la **práctica oficial** (el sitio ofrece un practice exam)
- [ ] Repasar todos los 🧠 de este archivo en voz alta
- [ ] Releer las notas de `docs/debugging-log.md`
- [ ] Revisar requisitos del proveedor (Examity/Webassessor) y probar el entorno
- [ ] Agendar el examen
- [ ] ✅ **Rendir**

---

## 📚 Recursos recomendados (en orden de valor)
1. **Study guide oficial** (fuente de verdad del contenido).
2. **docs.getdbt.com** — leer *directamente*, es de donde salen las preguntas. Priorizá: Reference (configs, commands, node selection), Best practices, Build (tests, snapshots, incremental).
3. **dbt Learn** (learn.getdbt.com): curso gratuito *dbt Fundamentals* (repaso) y *Advanced Materializations*, *Refactoring SQL*, *Jinja, Macros, Packages*.
4. **Practice exam oficial** (hacelo ~3 semanas antes, no al final).
5. **dbt Slack / Discourse** — buscar errores reales.
6. Libro: *The Data Warehouse Toolkit* (Kimball) — solo si flojea modelado.

## 🧠 Método de estudio sugerido
- **Ritmo:** 4–6 h/semana × ~16 semanas. 1 fase ≈ 1–2 semanas; Fase 1 ≈ 3 semanas.
- **Ciclo por fase:** leer docs (30%) → implementar en el proyecto con branch+PR (50%) → escribir 5–10 preguntas propias tipo examen en `docs/quiz/` (20%).
- **El examen es de opción múltiple con casos**: pregunta "¿qué pasa si…?". Por eso: *probá* cada comportamiento (¿qué hace `--select a b` vs `a,b`?) en vez de memorizar.
- **Repaso espaciado:** al empezar cada fase, 10 min revisando los 🧠 de la anterior.
