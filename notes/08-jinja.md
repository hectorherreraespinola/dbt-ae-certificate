# Jinja en dbt

**Fuente:** conocimiento general + pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-18). Los ejemplos se compilaron y ejecutaron en una copia del proyecto.
**Fase del mapa:** 1 (Jinja: `set`, `if`, `for`, `ref/source/var/env_var/target`, whitespace control) · Curso: *Jinja, Macros, and Packages*

## Qué es
**Jinja** es un lenguaje de plantillas de Python. dbt lo usa para convertir tus archivos `.sql` en SQL puro: primero **renderiza** el Jinja (compilar) y después envía el resultado al warehouse. El warehouse **nunca ve Jinja**.

SQL + Jinja = SQL dinámico: variables, condiciones, bucles y funciones.

## Los tres delimitadores
| Sintaxis | Nombre | Para qué | Ejemplo |
|---|---|---|---|
| `{{ ... }}` | Expresión | Imprimir un valor o llamar una función/macro | `{{ ref('stg_orders') }}` |
| `{% ... %}` | Sentencia | Lógica que no imprime: `set`, `if`, `for`, `macro` | `{% if target.name == 'dev' %}` |
| `{# ... #}` | Comentario | Nota que **no llega al SQL compilado** | `{# TODO #}` |

## Bloques de lógica (probados)
**Variables con `set`**
```sql
{% set metodos = ['credit_card', 'coupon'] %}
{% set umbral = var('min_amount', 100) %}
```
**Condicionales con `if`**
```sql
{% if target.name == 'dev' %}
, 'solo en dev' as nota
{% endif %}
```
**Bucles con `for`**
```sql
{% for m in metodos -%}
'{{ m }}' as col_{{ m }}{% if not loop.last %},{% endif %}
{% endfor %}
```
`loop.last` es verdadero en la última vuelta (para no dejar una coma de más).

**Filtros** (transforman un valor con `|`): `{{ metodos | join(",") | upper }}` → `CREDIT_CARD,COUPON`.

## Funciones y objetos propios de dbt
| Elemento | Qué hace | Resultado probado |
|---|---|---|
| `ref('modelo')` | Referencia otro modelo y crea la dependencia en el DAG | `"raw"."dbt_dev"."modelo"` |
| `source('fuente', 'tabla')` | Referencia una tabla cruda declarada en un `.yml` | `"raw"."stripe"."payment"` |
| `var('nombre', defecto)` | Lee una variable del proyecto o de `--vars` | `500` (de `dbt_project.yml`); con `--vars '{min_amount: 999}'` → `999` |
| `env_var('NOMBRE', defecto)` | Lee una variable de entorno | `sin_valor`; con `HOME_DEMO=hola` → `hola` |
| `target.name`, `target.type` | Datos del destino del `profiles.yml` | `dev`, `duckdb` |
| `config(...)` | Configura el modelo (ver [04-materializaciones.md](04-materializaciones.md)) | Desaparece del SQL |
| `this` | La relación del modelo actual (útil en incrementales) | — |
| `is_incremental()` | Verdadero en corridas incrementales | — |

Declarar una fuente (`models/sources.yml`):
```yaml
version: 2
sources:
  - name: stripe_src
    database: raw
    schema: stripe
    tables:
      - name: payment
```

## Whitespace control (probado)
Jinja deja líneas en blanco al renderizar. El guion en los delimitadores las recorta:
- `{%-` quita el espacio **antes**.
- `-%}` quita el espacio **después**.
```sql
select
{%- for i in [1,2] %}
  {{ i }} as c{{ i }}{% if not loop.last %},{% endif %}
{%- endfor %}
```
Compilado: `select` seguido de `1 as c1,` y `2 as c2`, sin líneas vacías sobrantes. No cambia el resultado de la consulta, solo la legibilidad del SQL compilado.

## Cómo ver el resultado de Jinja
```bash
dbt compile --select mi_modelo     # SQL con Jinja ya renderizado
```
Revisa `target/compiled/…`. Para depurar, compila y lee ese archivo.

## Relación con macros
Una **macro** es una función Jinja reutilizable (`{% macro %}`), ver [05-macros.md](05-macros.md). Jinja es el lenguaje; la macro es una forma de empaquetarlo.

## Trampas del examen
- Jinja se resuelve **al compilar**, antes de que el SQL llegue al warehouse.
- Un comentario SQL (`--`) **no impide** que el Jinja de esa línea se ejecute. Para ocultarlo usa `{# #}`.
- `{{ }}` imprime y `{% %}` no: un `{% set %}` no deja texto en el SQL.
- `env_var()` sin valor por defecto **falla** si la variable no existe.
- Las variables de `--vars` pisan a las de `dbt_project.yml`.
- `ref()` y `source()` crean dependencias; pegar el nombre a mano no las crea.
- Las variables de entorno con prefijo `DBT_ENV_SECRET_` se ocultan en los logs (_sin verificar_).

## Dudas abiertas
- ¿Qué otros filtros y funciones del contexto se usan en el examen (`run_query`, `log`, `exceptions`)?
- ¿Cómo se comporta `env_var()` sin valor por defecto? (dicho de memoria, no probado)

## Preguntas de repaso
1. ¿Qué diferencia hay entre `{{ }}` y `{% %}`?
2. ¿Qué ve el warehouse: el Jinja o el SQL renderizado?
3. ¿Cómo cambias el valor de una `var()` desde la línea de comandos?
4. ¿Qué hace el guion en `{%- ... -%}`?
5. ¿Para qué sirve `loop.last`?
