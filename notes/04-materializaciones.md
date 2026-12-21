# Materializaciones (view, table, ephemeral, incremental…)

**Fuente:** conocimiento general + pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-18). Lo marcado "probado" se ejecutó; el resto es de memoria, sin verificar.
**Fase del mapa:** 1 (Developing dbt models) · Curso: *Materialization Fundamentals*

## Qué es
La **materialización** define *cómo* dbt convierte el `select` de un modelo en un objeto del warehouse. El modelo siempre es un `select`; dbt genera el `create view/table …` alrededor.

## Las opciones
| Materialización | Qué crea | Cuándo usarla | Costo / trade-off |
|---|---|---|---|
| `view` (por defecto) | Una vista | Staging, modelos ligeros, datos que cambian siempre | Barata de construir; **cada consulta recalcula todo** |
| `table` | Una tabla física | Marts y modelos pesados que se consultan mucho | Rápida de leer; se **reconstruye entera** en cada run |
| `ephemeral` | **Nada**: se incrusta como CTE en los modelos que la usan | Lógica intermedia pequeña y reutilizable | No se puede consultar directo ni probar aislada; CTEs anidadas dificultan depurar |
| `incremental` | Una tabla que solo recibe filas nuevas/cambiadas | Tablas grandes de eventos o hechos | Más compleja; hay que decidir cómo detectar filas nuevas |
| `materialized_view` | Vista materializada gestionada por el warehouse | Cuando el adapter la soporta y quieres refresco automático | Depende del adapter (_no probado; no sé si DuckDB la soporta_) |

Seeds y snapshots son otros tipos de recurso, no materializaciones de modelo.

## Cómo se configura
```sql
-- en el propio modelo
{{ config(materialized='table') }}
select ...
```
```yaml
# en dbt_project.yml (aplica a toda una carpeta)
models:
  jaffle_shop:
    +materialized: view
    marts:
      +materialized: table
```
**Precedencia (de menor a mayor):** `dbt_project.yml` < properties `.yml` < `config()` en el SQL. Lo más específico gana.

## Global vs específico (probado)
- **Global:** `dbt_project.yml` fija el valor por defecto para un proyecto o carpeta.
- **Específico:** `{{ config(...) }}` dentro del modelo fija el valor solo para ese modelo y **gana** sobre el global.

Prueba con el proyecto en `+materialized: table` (global):
| Modelo | Tiene `config()` | Resultado |
|---|---|---|
| `hereda_global` | No | `BASE TABLE` (hereda el global) |
| `solo_vista` | `{{ config(materialized='view') }}` | `VIEW` (el específico gana) |

Regla práctica: pon el valor más común en `dbt_project.yml` por carpeta (`staging` → view, `marts` → table) y usa `config()` solo para las excepciones.
Relación con macros: `config()` se escribe como una llamada de macro, ver [05-macros.md](05-macros.md).

## Probado en DuckDB (`course_jaffle_shop` en copia de pruebas)
| Modelo | Config | Resultado en la base |
|---|---|---|
| `stg_orders_view` | por defecto (`view`) | `VIEW` |
| `stg_payments_table` | `materialized='table'` | `BASE TABLE`, 120 filas |
| `int_eph` | `materialized='ephemeral'` | **no aparece** en la base; en el SQL compilado de quien lo usa sale como `with __dbt__cte__int_eph as (...)` |
| `fct_incr` | `incremental`, `unique_key='order_id'` | 1ª corrida: 99 filas; 2ª corrida: **1 fila** procesada |

Incremental:
```sql
{{ config(materialized='incremental', unique_key='order_id') }}
select order_id, order_date, ...
from {{ ref('stg_orders') }}
{% if is_incremental() %}
where order_date >= (select max(order_date) from {{ this }})
{% endif %}
```
- `is_incremental()` es **falso** en la primera corrida y con `--full-refresh`, y verdadero en las siguientes.
- `{{ this }}` es la tabla que se está construyendo.
- `dbt run --full-refresh` descarta la tabla y la reconstruye entera (probado: volvió a 99 filas).

## Estrategias incrementales (de memoria, sin verificar)
`append`, `delete+insert`, `merge`, `insert_overwrite`, `microbatch`. Qué estrategias soporta cada adapter varía; revisar la doc de DuckDB antes de elegir. `unique_key` y `on_schema_change` también influyen.

## Trampas del examen
- `ephemeral` **no crea objeto**: no la encontrarás en el warehouse.
- Un `view` encadenado a otros `view` puede volverse lento: cada nivel recalcula.
- Incremental sin `unique_key` con estrategia que lo necesite puede **duplicar filas**.
- `--full-refresh` solo afecta a los incrementales (y seeds); no cambia views ni tables.
- `config()` en el SQL gana sobre `dbt_project.yml`.

## Dudas abiertas
- ¿Qué estrategias incrementales y materializaciones soporta `dbt-duckdb`?
- ¿Qué cambia con `on_schema_change`?

## Preguntas de repaso
1. ¿Qué diferencia hay entre `view` y `table` al consultar y al construir?
2. ¿Por qué un modelo `ephemeral` no aparece en el warehouse?
3. ¿Cuándo es falso `is_incremental()`?
4. ¿Qué config gana: `dbt_project.yml` o `config()` en el modelo?
