# Macros (Jinja)

**Fuente:** conocimiento general + pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-18). Los ejemplos de código se ejecutaron.
**Fase del mapa:** 1 (Developing dbt models) · Curso: *Jinja, Macros, and Packages*

## Qué es una macro
Una **macro** es una función escrita en **Jinja** que devuelve texto, normalmente SQL. Sirve para no repetir código (principio DRY). dbt la **expande al compilar**: el warehouse nunca ve Jinja, solo el SQL resultante.

Jinja se escribe con tres delimitadores:
| Sintaxis | Para qué |
|---|---|
| `{{ ... }}` | Imprimir un valor o llamar una macro / `ref` / `source` |
| `{% ... %}` | Lógica: `if`, `for`, `set`, `macro` |
| `{# ... #}` | Comentario de Jinja (no llega al SQL) |

## Dónde viven
Archivos `.sql` en la carpeta `macros/`. Cada archivo puede definir varias macros.

## Ejemplo 1: macro simple (probada)
`macros/cents_to_dollars.sql`
```sql
{% macro cents_to_dollars(column_name, scale=2) %}
    round({{ column_name }} / 100.0, {{ scale }})
{% endmacro %}
```
Uso en un modelo:
```sql
select id as payment_id, {{ cents_to_dollars('amount') }} as amount
from raw.stripe.payment
```
SQL compilado (`target/compiled/…`):
```sql
select id as payment_id,
    round(amount / 100.0, 2) as amount
from raw.stripe.payment
```
- `scale=2` es un **argumento con valor por defecto**.
- El argumento se pasa como texto (`'amount'`), porque dbt pega ese texto en el SQL.

## Ejemplo 2: macro que genera SQL con un bucle (probada)
`macros/payments_by_method.sql`
```sql
{% macro payments_by_method(methods) %}
    {% for m in methods %}
    sum(case when payment_method = '{{ m }}' then amount else 0 end) as {{ m }}_amount
    {%- if not loop.last %},{% endif %}
    {% endfor %}
{% endmacro %}
```
Uso:
```sql
select order_id,
    {{ payments_by_method(['credit_card', 'bank_transfer', 'coupon', 'gift_card']) }}
from payments
group by 1
```
Resultado (ejecutado): una columna por método, p. ej. pedido 1 → `credit_card_amount = 10`, el resto `0`.
- `loop.last` evita la coma final.
- `{%-` con guion **quita espacios en blanco** previos (whitespace control).

## Global vs específico con macros (probado)
**`config()` también es una llamada de macro.** Técnicamente es una función integrada del contexto Jinja de dbt, pero se escribe y se expande igual: `{{ config(materialized='view') }}` **desaparece del SQL compilado** (en `target/compiled/` no queda rastro) y solo deja su efecto sobre cómo se materializa ese modelo.
- Por eso lo específico (`config()` en el modelo) pisa a lo global (`dbt_project.yml`). Detalle y prueba en [04-materializaciones.md](04-materializaciones.md).

**Ámbito de las macros:**
| Dónde está la macro | Cómo se llama | Alcance |
|---|---|---|
| `macros/` de tu proyecto | `{{ saludo() }}` | Todo el proyecto |
| Un paquete (`dbt_utils`) | `{{ dbt_utils.star(...) }}` con prefijo | Quien lo instale con `packages.yml` |
| Integrada de dbt | `{{ ref() }}`, `{{ config() }}`, `{{ is_incremental() }}` | Siempre disponible |

Probado: una macro `saludo()` definida en `macros/` se usó desde un modelo sin importar nada (`'hola desde macros/'`). Una macro de proyecto con el mismo nombre que una de un paquete: _regla de prioridad sin verificar (ver `dispatch`)_.

## Cómo ver qué hace una macro
```bash
dbt compile --select mi_modelo      # genera target/compiled/...
dbt show --select mi_modelo         # ejecuta y muestra filas
```
Abre `target/compiled/` para ver el SQL real. `target/run/` muestra lo que se envió con el `create ... as`.

## Macros y paquetes
- dbt trae macros integradas (`ref`, `source`, `config`, `is_incremental`, `this`).
- Los **packages** (p. ej. `dbt_utils`) aportan más macros; se instalan con `packages.yml` y `dbt deps`.
- Una macro de tu proyecto puede **sobrescribir** una de un paquete (ver `dispatch`, fase 6; _sin verificar_).

## Trampas del examen
- La macro se resuelve **al compilar**, no al ejecutar: el warehouse nunca ve Jinja.
- Los comentarios SQL (`--`) no ocultan Jinja: dentro de ellos, Jinja **sí se ejecuta**; usa `{# #}`.
- `//` **no es un comentario SQL**: provoca un error de sintaxis (lo encontramos en `customers.sql`).
- Una macro devuelve texto; no ejecuta consultas salvo que use `run_query` (_no probado_).

## Dudas abiertas
- ¿Cómo se escribe un test genérico propio con `{% test %}` (fase 2)?
- ¿Cómo funciona `dispatch` para sobrescribir macros de paquetes?

## Preguntas de repaso
1. ¿Qué ve el warehouse: la macro o su resultado?
2. ¿Para qué sirve `loop.last` en un `for` de Jinja?
3. ¿Dónde se guardan las macros y cómo ves el SQL que producen?
4. ¿Qué diferencia hay entre `{{ }}` y `{% %}`?
