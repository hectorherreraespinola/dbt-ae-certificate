# Setup de la extensión dbt para VS Code (primera vez)

**Fuente:** curso learn.getdbt.com, intro de "Set up the dbt VS Code Extension" · **Fecha:** 2026-12-18
**Fase del mapa:** 0 (Setup)

## Conceptos clave
- El curso es de **desarrollo local**: se necesita VS Code, el **dbt Fusion Engine**, una plataforma de datos y un proveedor de Git.
- La extensión de VS Code y Fusion se pueden instalar en cualquier momento, a título individual.
- La plataforma de datos debe ser compatible con dbt. Si no tienes una, el curso guía la configuración y la carga de datos de ejemplo en las más comunes.
- Se elige **UNA** plataforma y se ven solo los dos videos de setup correspondientes completos. Los videos de las otras plataformas hay que abrirlos (click) solo para que el progreso llegue al 100%.
- Las demos usan **Snowflake** y un **Mac**; en Windows o Linux los comandos pueden variar.
- Alternativa si no te sientes cómodo en local: el curso *dbt Fundamentals*, que usa la plataforma dbt.
- Habilidades que el curso quiere que practiques: **usar la documentación y depurar errores** (enlaza con la Fase 5).
- Revisar términos y precios de las pruebas gratuitas de las plataformas y **anotar fechas límite**.

## En nuestro proyecto
- Nuestro plan es **dbt Core 1.11 + dbt-duckdb**. El curso usa **Fusion + Snowflake**, que es otro motor y otra plataforma.
- **Verificado (2026-12-18, búsqueda web):** la doc oficial tiene una página "Connect DuckDB to Fusion" y el adapter está en **beta**, con funciones de `dbt-duckdb` aún sin soporte. El driver incluido no carga extensiones de DuckDB (httpfs, parquet...); para usarlas hay que instalar el driver con `dbc`. Una página de upgrade no lista DuckDB entre los adapters, así que las fuentes no coinciden: **confirmar en la doc viva**. Un post de DuckDB (sep 2026) dice que el adapter de DuckDB viene integrado en "dbt v2".
- Aviso: una fuente de feb 2026 lista como no soportados en Fusion los **Python models** y algunos tipos avanzados. Eso afectaría a nuestra práctica de Python models.

## Decisión (2026-12-18)
- **No usamos Snowflake** (trial limitado en tiempo, hay que pagar después). El curso permite elegir UNA plataforma; de las otras solo se abren los videos para llegar al 100%.
- **Usamos DuckDB para todo**: ejercicios del curso y `ecommerce_dbt`. Sin cuentas, sin costo, sin vencimiento.
  - Los datos de ejemplo del curso se cargan a mano desde CSV (hay que ver qué datos usa el primer ejercicio).
  - `profiles.yml` apunta a un archivo `.duckdb` local.
  - **Plan B** si Fusion + DuckDB (beta) falla: dbt Core con `dbt-duckdb`, mismos modelos y comandos, sin las funciones de la extensión.
- **BigQuery gratis** queda como respaldo: para un ejercicio que se trabe en DuckDB, y para conectar dbt Cloud en la Fase 8 (el plan free de Cloud no se conecta a DuckDB local). Límites de la capa gratuita: _sin verificar_.
- Fecha límite de trial: _no aplica_.

## Core vs Fusion
| | dbt Core | dbt Fusion |
|---|---|---|
| Lenguaje | Python | Rust |
| Velocidad | Más lento al parsear/compilar proyectos grandes | Mucho más rápido |
| Análisis del SQL | No lo entiende: lo envía al warehouse y falla ahí | **Análisis estático**: detecta errores de SQL y columnas al compilar |
| Extensión de VS Code | Sin ella | La extensión depende de Fusion (autocompletado, lineage, errores en el editor) |
| Adapters | Muchos, estables | Menos, algunos en beta (DuckDB) |
| Python models / algunas funciones | Soportados | Con huecos (según fuentes, sin verificar en doc oficial) |
| Licencia | Open source (Apache 2.0) | Distinta; revisar antes de depender de ella |

_Tabla de conocimiento general, no verificada punto por punto contra la doc actual._

**Probado en `course_jaffle_shop/` (2026-12-18):** `debug`, `build` y `show` pasan con **Core 1.11.17** y con **Fusion 2.0.20** usando el mismo `profiles.yml` (DuckDB). Fusion: `~/.local/bin/dbt` o alias `dbtf`; con el venv activo, `dbt` es Core.

**Para el examen:** la study guide es v1.11 (Core). Practicar comandos con Core; Fusion para el curso y la extensión.

## Trampas del examen
- Distinguir **dbt Core**, **dbt Fusion Engine** y **dbt platform (Cloud)**: son cosas distintas.

## Dudas abiertas
- ¿Qué funciones de `dbt-duckdb` faltan en Fusion (issues #1593 y #1464 del repo dbt-fusion)? ¿Entran Python models?
- ¿Los ejercicios del curso exigen Fusion o funcionan con Core?
- ¿Qué datos de ejemplo usa el primer ejercicio y dónde se descargan?
- ¿Algún ejercicio depende de algo exclusivo de Snowflake?

## Preguntas de repaso
1. ¿Qué cuatro componentes necesitas para el desarrollo local del curso?
2. ¿Qué ofrece el curso si no te sientes cómodo en local?
3. ¿En qué se diferencian Core, Fusion y la plataforma dbt?
