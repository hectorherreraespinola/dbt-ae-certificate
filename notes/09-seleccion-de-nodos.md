# Selección de nodos: upstream, downstream y operadores

**Fuente:** conocimiento general + pruebas propias con `dbt ls` en DuckDB, dbt Core 1.11.17 (2026-12-18). Los resultados de las tablas se ejecutaron en una copia del proyecto.
**Fase del mapa:** 1 (Selección de nodos: `+`, `@`, `tag:`, `path:`, `--exclude`, `a,b` vs `a b`)

## Upstream y downstream
Un proyecto dbt es un **DAG** (grafo de dependencias), creado por `ref()` y `source()`.
- **Upstream (aguas arriba):** de lo que un modelo **depende**; sus ancestros. Se construyen **antes**.
- **Downstream (aguas abajo):** lo que **depende de él**; sus descendientes. Se construyen **después**.

DAG de la prueba:
```
stg_payments_table ──► int_eph ──► fct_incr ──► dim_orders ──► mart_final
                                      ▲
stg_orders_view ──────────────────────┘
```
Para `fct_incr`: upstream = `int_eph`, `stg_orders_view`, `stg_payments_table`. Downstream = `dim_orders`, `mart_final`.

## El operador `+`
El `+` se pega **al lado del modelo** y su posición dice la dirección:
| Selector | Significado | Resultado probado |
|---|---|---|
| `fct_incr` | Solo ese modelo | `fct_incr` |
| `+fct_incr` | El modelo y **todo su upstream** | `fct_incr int_eph stg_orders_view stg_payments_table` |
| `fct_incr+` | El modelo y **todo su downstream** | `dim_orders fct_incr mart_final` |
| `+fct_incr+` | Upstream y downstream | los 6 modelos de la cadena |
| `1+fct_incr` | Upstream, solo **1 nivel** de padres | `fct_incr int_eph stg_orders_view` |
| `fct_incr+1` | Downstream, solo **1 nivel** de hijos | `dim_orders fct_incr` |

Regla para recordarlo: el `+` mira hacia donde apunta. `+modelo` mira hacia atrás (padres); `modelo+` mira hacia delante (hijos). El número limita cuántos niveles.

## Cómo correr upstream
```bash
dbt run   --select +fct_incr      # construye fct_incr y todo lo que necesita antes
dbt build --select +fct_incr      # igual, pero también ejecuta sus tests
dbt ls    --select +fct_incr      # solo LISTA lo seleccionado, sin ejecutar (ideal para comprobar)
```
- Usa `dbt ls` primero para ver qué se seleccionará, antes de ejecutar.
- Aunque selecciones solo un modelo, dbt respeta el **orden del DAG** dentro de lo seleccionado.
- Si seleccionas `fct_incr` **sin** `+`, dbt **no** construye sus padres: fallará si no existen todavía en el warehouse.

Cuándo usarlo:
- **`+modelo`:** construir un modelo por primera vez, o asegurarte de que sus dependencias estén actualizadas.
- **`modelo+`:** tras cambiar un modelo, reconstruir todo lo que lo usa.

## Otros operadores
| Operador | Significado | Resultado probado |
|---|---|---|
| `@modelo` | Modelo + sus descendientes + **los ancestros de esos descendientes** (típico de CI) | con `@int_eph`: toda la cadena de 6 modelos |
| espacio `a b` | **Unión**: lo que cumple a **o** b | `stg_orders_view dim_orders` → ambos |
| coma `a,b` | **Intersección**: lo que cumple a **y** b | `+dim_orders,+mart_final` → `dim_orders fct_incr int_eph stg_orders_view stg_payments_table` |
| `--exclude x` | Quita nodos de la selección | `+fct_incr --exclude int_eph` → `fct_incr stg_orders_view stg_payments_table` |

Más métodos de selección (de memoria, sin probar aquí): `tag:nombre`, `path:models/staging`, `config.materialized:table`, `source:`, `resource_type:`, `test_type:`, `state:modified+` (fase 7).

## Trampas del examen
- `+modelo` = upstream; `modelo+` = downstream. Confundirlos es el error clásico.
- Espacio = **unión**; coma = **intersección**.
- `dbt run --select modelo` **no** construye los padres.
- `@` incluye también los ancestros de los descendientes, por eso selecciona más que `modelo+`.
- `dbt ls` no ejecuta nada: úsalo para validar una selección.
- Con `build`, si un test falla, los descendientes de ese nodo se **saltan** (_sin verificar aquí_).

## Dudas abiertas
- Cómo combinar `state:modified+` con `--defer` (fase 7).
- Uso de `selectors.yml` para guardar selecciones con nombre.

## Preguntas de repaso
1. ¿Qué construye `dbt run --select +mart_final`?
2. ¿Qué diferencia hay entre `fct_incr+` y `@fct_incr`?
3. ¿Qué devuelve `--select a b` y qué `--select a,b`?
4. ¿Cómo compruebas qué modelos se seleccionarán sin ejecutarlos?
5. ¿Qué pasa si corres `dbt run --select fct_incr` y sus padres no existen?
