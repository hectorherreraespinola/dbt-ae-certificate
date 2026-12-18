# ELT vs ETL

**Fuente:** artículo de dbt Labs "ELT vs ETL" · **Fecha:** 2026-12-18
**Fase del mapa:** contexto general (Fase 0 / base conceptual)

## Conceptos clave
- **Diferencia central:** *cuándo y dónde* se transforma el dato.
  - **ETL:** Extract → Transform → Load. Se transforma **antes** de cargar al destino.
  - **ELT:** Extract → Load → Transform. Se carga el dato crudo y se transforma **dentro del warehouse**, con su capacidad de cómputo.
- ELT nace en entornos cloud-native (Snowflake, BigQuery, Redshift).
- **dbt es la "T" de ELT**: transforma dentro del warehouse; no extrae ni carga.
- La "EL" la hace otra herramienta de ingesta (el artículo menciona Fivetran).

## Comparación rápida
| | ETL | ELT |
|---|---|---|
| Orden | Extract → **Transform** → Load | Extract → Load → **Transform** |
| Dónde se transforma | Motor intermedio, antes del destino | Dentro del warehouse |
| Qué se carga | Dato ya limpio y estructurado | Dato crudo |
| Reprocesar | Hay que volver a pasar por el pipeline | Se re-transforma desde el crudo ya cargado |

## Cuándo usar cada uno
**ELT** (el caso de dbt):
- Warehouse cloud potente (Snowflake, BigQuery, Redshift, DuckDB).
- Se quiere el dato disponible rápido y transformar de forma iterativa.
- Analistas que transforman con SQL sin depender del equipo de ingesta.

**ETL puede tener más sentido** (criterio general, *no sale del artículo*):
- Datos sensibles que no deben llegar crudos al warehouse (enmascarar o eliminar PII antes de cargar).
- Destino on-premise o con poca capacidad de cómputo.
- Volúmenes enormes que conviene filtrar o reducir antes de cargar.

## Ventajas de ELT (según el artículo)
| Ventaja | Idea |
|---|---|
| Aprovecha la infraestructura cloud | El warehouse hace el trabajo pesado a escala |
| Datos disponibles más rápido | El crudo se carga de inmediato, sin esperar transformaciones |
| Eficiencia de costos | Menos hardware on-prem y menos herramientas ETL complejas |
| Transformación flexible e iterativa | El crudo ya está cargado: se reprocesa sin recargar |
| Democratización del dato | Analistas transforman sin cuello de botella upstream |

## Qué aporta dbt al flujo ELT
- Transformaciones **versionadas** (control de versiones, colaboración).
- **Automatización y scheduling**.
- **Testing** integrado para calidad e integridad.

## En nuestro proyecto
- `scripts/generate_raw_data.py` hace el papel de **EL**: deja datos crudos en DuckDB (`raw.*`).
- Los modelos dbt (staging → intermediate → marts) son la **T**, dentro de DuckDB.

## Trampas del examen
- dbt **no** extrae ni carga datos: solo transforma lo que ya está en el warehouse.
- "ELT" no significa que no se transforme antes: significa que no se transforma *antes de cargar*.

## Dudas abiertas
-

## Preguntas de repaso
1. ¿En qué paso del flujo actúa dbt, y qué herramienta cubre el resto?
2. ¿Por qué ELT permite iterar sin recargar datos?
3. ¿Qué parte de ELT simula `generate_raw_data.py` en este proyecto?
