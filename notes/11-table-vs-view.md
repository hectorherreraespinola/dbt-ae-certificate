# Table vs View

**Fuente:** pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-18) + conocimiento general. Lo marcado "probado" se ejecutó en una copia del proyecto. Complementa [04-materializaciones.md](04-materializaciones.md).
**Fase del mapa:** 1 · Curso: *Materialization Fundamentals*

## La diferencia en una frase
- **View:** guarda **la consulta**. Cada vez que la lees, se vuelve a ejecutar sobre los datos actuales.
- **Table:** guarda **el resultado**. Lee rápido, pero queda fija hasta que dbt la reconstruya.

## Prueba (la clave de la nota)
Dos modelos idénticos (`select count(*) from raw.jaffle_shop.orders`), uno `view` y otro `table`:

| Momento | `view` | `table` |
|---|---|---|
| Tras `dbt build` | 99 | 99 |
| Tras insertar 1 pedido nuevo en la fuente | **100** | **99** (desactualizada) |
| Tras `dbt run` | 100 | **100** (reconstruida) |

Lo que guarda la vista en la base (probado): solo el texto de la consulta
```sql
CREATE VIEW dbt_dev.ped_view AS SELECT count_star() AS n FROM jaffle_shop.orders;
```
No contiene datos.

## Cómo la crea dbt
| | View | Table |
|---|---|---|
| SQL generado | `create view … as (select …)` | `create table … as (select …)` |
| Al correr `dbt run` | Reemplaza la definición (casi instantáneo) | **Recalcula y reescribe todo** el resultado |
| Dónde se paga el cómputo | **Cada consulta** | **Una vez**, al construir |

## Cuándo usar cada una
| Situación | Mejor |
|---|---|
| Capa de staging (limpieza ligera) | **view** |
| Datos que siempre deben estar al día sin reconstruir | **view** |
| Modelo con joins o agregaciones pesadas | **table** |
| Marts que consultan BI y analistas muchas veces | **table** |
| Tabla muy grande que crece por eventos | `incremental` (ver nota 04) |
| Poco uso y consulta rápida | **view** |

Regla práctica: empieza con **view**. Pasa a **table** cuando la consulta se vuelva lenta o se use mucho.

## Trade-offs
| | View | Table |
|---|---|---|
| Construcción | Barata | Más costosa |
| Lectura | Más lenta si la lógica es pesada | Rápida |
| Frescura | Siempre actual | Tan fresca como el último `dbt run` |
| Almacenamiento | Casi ninguno | Ocupa espacio |
| Riesgo | **Vistas encadenadas**: cada nivel recalcula todo lo anterior | Datos viejos si olvidas reconstruir |

## Cómo elegir en dbt
```sql
{{ config(materialized='table') }}   -- en el modelo (gana)
```
```yaml
# dbt_project.yml (valor por carpeta)
models:
  mi_proyecto:
    staging:
      +materialized: view
    marts:
      +materialized: table
```
Patrón habitual: **staging = view, marts = table**. Para la precedencia entre ambas formas ver la nota 04.

## Lo que no medí
La **velocidad** real. Con 99 filas la diferencia no se nota. En tablas grandes, la tabla gana en lectura y la vista en construcción, pero no lo probé aquí.

## Trampas del examen
- La vista **no almacena datos**; por eso siempre refleja la fuente actual.
- La tabla puede quedar **desactualizada** hasta el próximo `dbt run`.
- `dbt run` sobre una tabla la **reconstruye entera**; solo `incremental` evita eso.
- El tipo por defecto de dbt es **view**.
- Una vista que lee otras vistas puede ser lenta aunque cada una sea simple.

## Dudas abiertas
- ¿Cuánto cambia el rendimiento en tablas grandes con DuckDB? (no medido)

## Preguntas de repaso
1. ¿Qué guarda una vista y qué guarda una tabla?
2. Si cambia la fuente, ¿cuál refleja el cambio sin correr dbt?
3. ¿Por qué staging suele ser view y marts table?
4. ¿Qué riesgo trae encadenar muchas vistas?
5. ¿Cuál es la materialización por defecto de dbt?
