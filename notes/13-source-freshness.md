# Source freshness (frescura de las fuentes)

**Fuente:** pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-30) + conocimiento general. Todos los resultados de las tablas se ejecutaron en un proyecto de pruebas.
**Fase del mapa:** 2 (Source freshness) y 6/7 (`source_status`) · Curso: *Advanced Testing*

## Qué es
**Source freshness** comprueba **cuánto hace que llegaron datos nuevos** a una tabla cruda (source). No valida el contenido: valida que la carga (la "EL" de ELT, ver [01-elt-vs-etl.md](01-elt-vs-etl.md)) no se haya detenido.

dbt consulta el valor máximo de una columna de fecha de carga (`loaded_at_field`), lo compara con la hora actual y decide el estado.

## Los tres estados
| Estado | Cuándo | Salida de dbt |
|---|---|---|
| **PASS** | La antigüedad es menor que `warn_after` | `PASS freshness of jaffle_shop.orders` |
| **WARN** | Supera `warn_after` pero no `error_after` | `WARN freshness of …` |
| **ERROR** | Supera `error_after` | `ERROR STALE freshness of …` |

Con umbrales de 24 h (warn) y 48 h (error), probé cambiando la fecha de carga de los datos:
| Antigüedad del dato | Resultado | Código de salida |
|---|---|---|
| 0 h | PASS | 0 |
| 30 h | WARN | 0 |
| 50 h | ERROR STALE | **1** |

El código de salida distinto de cero en ERROR permite que un job o un CI falle.

## El YAML
`models/sources.yml`
```yaml
version: 2

sources:
  - name: jaffle_shop
    database: raw
    schema: jaffle_shop
    config:
      freshness:                       # por defecto para todas las tablas de la fuente
        warn_after: {count: 24, period: hour}
        error_after: {count: 48, period: hour}
      loaded_at_field: _etl_loaded_at
    tables:
      - name: orders
      - name: customers
        config:
          freshness: null              # esta tabla NO se revisa
```
| Clave | Qué hace |
|---|---|
| `loaded_at_field` | Columna con la fecha/hora de carga de cada fila. Hay que indicarla (ver abajo) |
| `warn_after` | Umbral que produce **warning** |
| `error_after` | Umbral que produce **error** |
| `count` + `period` | Cantidad y unidad: `minute`, `hour` o `day` |
| `filter` | Condición SQL para mirar solo parte de las filas |
| `freshness: null` | Desactiva la revisión en una tabla concreta |

**Niveles de configuración:** se puede poner en la **fuente** (aplica a todas sus tablas) o en una **tabla** (pisa a la de la fuente). Probé que una tabla con `freshness: null` queda excluida, y una tabla con sus propios umbrales usa los suyos.

### Frecuencia (qué umbral elegir)
Los umbrales deben reflejar **cada cuánto debería cargarse** la tabla, con margen:
| Carga esperada | `warn_after` | `error_after` |
|---|---|---|
| Cada hora | 2 horas | 6 horas |
| Diaria | 24 horas | 48 horas |
| Semanal | 8 días | 15 días |

Esos valores son una regla práctica mía. La **frecuencia con que se revisa** la frescura la decide **cuándo ejecutas** `dbt source freshness`, normalmente en un job programado. dbt no lo hace solo al correr `dbt build`.

### `filter` (probado)
```yaml
- name: orders
  config:
    freshness:
      warn_after: {count: 12, period: hour}
      error_after: {count: 24, period: hour}
      filter: "status = 'completed'"
```
Aparece en `sources.json` como `'filter': "status = 'completed'"`. Sirve para ignorar filas que no cuentan, por ejemplo registros de prueba.

## Comandos
```bash
dbt source freshness                                      # todas las fuentes configuradas
dbt source freshness --select source:jaffle_shop.orders   # una tabla (probado)
```
- Genera `target/sources.json` con, por tabla: `status`, `max_loaded_at_time_ago_in_s` (en el ensayo `180000.8` s = 50 h) y los `criteria` usados.
- **No forma parte de `dbt build`:** hay que ejecutarlo aparte.

## Si falta `loaded_at_field` (probado)
```
The configured adapter does not support metadata-based freshness.
A loaded_at_field must be specified for source 'jaffle_shop.orders'.
```
En DuckDB hay que indicarlo siempre. Otros adapters (Snowflake, BigQuery…) pueden usar los metadatos de la tabla sin columna (_sin verificar aquí_).

## Reconstruir solo lo que cambió: `source_status`
`sources.json` guarda el estado. Con él se pueden seleccionar modelos cuyas fuentes **se refrescaron** desde una corrida anterior:
```bash
dbt source freshness                                     # corrida anterior, guardada como estado
cp target/sources.json prev/sources.json
# … pasa el tiempo y llegan datos nuevos …
dbt source freshness
dbt build --select "source_status:fresher+" --state prev
```
Probado: con datos nuevos, `dbt ls --select source_status:fresher+ --state prev` devuelve el modelo que usa esa fuente (`stg_orders`); sin datos nuevos, no devuelve nada. Detalle de `--state` en la fase 7.

## Errores que vimos en este proyecto
- `_etl_loaded_at` no existía en los CSV públicos → `Binder Error: Referenced column "_etl_loaded_at" not found`. Se añadió al cargar los datos (ver `scripts/load_jaffle_shop.py`).
- Con Fusion el mismo fallo aparece como `DbDriverFailed (dbt1308)`.

## Trampas del examen
- Freshness mide **cuándo llegó el último dato**, no si el dato es correcto.
- Necesita **`loaded_at_field`** (salvo adapters con metadatos) y al menos `warn_after` o `error_after`.
- **No** se ejecuta con `dbt build` ni `dbt run`: hay que correr `dbt source freshness`.
- Lo que se configura en la **tabla** gana sobre lo de la **fuente**.
- `freshness: null` en una tabla la excluye.
- El resultado se guarda en `target/sources.json`, no en `run_results.json`.
- WARN no hace fallar el comando; ERROR sí (código de salida 1).

## Dudas abiertas
- ¿Cómo funciona `loaded_at_query` (alternativa a `loaded_at_field`)? _no probado_
- ¿Cómo se programa `dbt source freshness` en un job de dbt Cloud (fase 8)?

## Preguntas de repaso
1. ¿Qué tres estados puede tener una fuente y qué umbral dispara cada uno?
2. ¿Dónde se configura la frescura y qué nivel gana, el de fuente o el de tabla?
3. ¿Qué comando la ejecuta y por qué `dbt build` no lo hace?
4. ¿Qué archivo guarda el resultado y qué selector lo usa después?
5. ¿Para qué sirve `filter`?
