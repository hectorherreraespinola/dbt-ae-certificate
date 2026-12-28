# Introducción a YAML en dbt

**Fuente:** pruebas propias en DuckDB con dbt Core 1.11.17 (2026-12-23) + conocimiento general. Los ejemplos se ejecutaron en un proyecto de pruebas.
**Fase del mapa:** 1 (configs, sources) y 2–3 (tests, documentación) · Curso: *Materialization Fundamentals* / *dbt Fundamentals*

## Qué es YAML y para qué lo usa dbt
**YAML** es un formato de texto para escribir configuración de forma legible. dbt lo usa para **describir** el proyecto, mientras que el SQL lo **transforma**:
| Archivo | Para qué |
|---|---|
| `dbt_project.yml` | Configuración del proyecto (nombre, rutas, materialización por carpeta, `vars`) |
| `profiles.yml` | Conexión al warehouse (fuera del proyecto o con `--profiles-dir`) |
| `schema.yml` (cualquier nombre `.yml` en `models/`) | **Properties**: fuentes, descripciones, tests y config de modelos y columnas |
| `packages.yml` | Paquetes a instalar con `dbt deps` |
| `selectors.yml` | Selecciones guardadas con nombre |

dbt **no** exige el nombre `schema.yml`: lee todos los `.yml` de las carpetas del proyecto.

## Sintaxis básica
| Elemento | Ejemplo |
|---|---|
| Clave y valor | `name: stg_customers` |
| Anidación (con **espacios**) | una clave debajo de otra, con más sangría |
| Lista | cada elemento empieza con `- ` |
| Comentario | `# esto no se lee` |
| Texto con caracteres especiales | entre comillas: `description: "Clientes: uno por fila."` |
| Números y booleanos | `version: 2`, `enabled: true` |

**Reglas que más fallan**
- La sangría usa **espacios**, nunca **tabuladores**.
- Todos los elementos de un mismo nivel deben tener **la misma sangría**.
- Después de `:` va un espacio.
- Una lista y su contenido se alinean con cuidado: `- name: x` y la clave siguiente (`description:`) van alineadas con `name`.

## Ejemplo completo (probado)
`models/schema.yml`
```yaml
version: 2

sources:
  - name: jaffle_shop          # nombre lógico usado en source()
    database: raw
    schema: jaffle_shop
    tables:
      - name: customers
      - name: orders

models:
  - name: stg_customers
    description: "Clientes limpios, uno por fila."
    config:
      materialized: table
    columns:
      - name: customer_id
        description: Clave primaria.
        data_tests:
          - unique
          - not_null
```
Resultado ejecutado con `dbt build`:
- El modelo se creó como **tabla** (`BASE TABLE`, 100 filas): la config del YAML se aplicó.
- Los dos tests pasaron: `not_null_stg_customers_customer_id` y `unique_stg_customers_customer_id`.
- La descripción aparece en el `manifest.json`: `Clientes limpios, uno por fila.`

Con `source('jaffle_shop', 'customers')` en el SQL, el nombre de la fuente y de la tabla vienen de este YAML.

## Qué se puede declarar
- **`sources:`** tablas crudas (`database`, `schema`, `tables`). Se usan con `{{ source() }}`.
- **`models:`** para cada modelo: `description`, `config`, `columns`.
- **`columns:`** con `description` y `data_tests`.
- **`data_tests:`** tests genéricos (`unique`, `not_null`, `accepted_values`, `relationships`). En versiones anteriores se llamaba `tests:` (_sin verificar el cambio de nombre_).
- Otros bloques (de memoria, sin probar): `seeds:`, `snapshots:`, `exposures:`, `unit_tests:`, `groups:`.

## Errores típicos y qué mensaje da dbt (probados)
| Error | Mensaje de dbt (resumido) | Cuándo falla |
|---|---|---|
| Sangría desalineada | `while parsing a block collection … did not find expected '-' indicator` + línea y columna | Al leer el proyecto (`parse`) |
| Tabulador | `found character that cannot start any token` + línea y columna | Al leer el proyecto |
| Test mal escrito (`uniqe`) | **Pasa `parse`**; falla al ejecutar: `ERROR uniqe_stg_customers_customer_id` | En `dbt build` o `dbt test` |
| Fuente sin declarar | `depends on a source named 'jaffle_shop.customers' which was not found` | Al compilar |

Consejo: el mensaje de error de YAML trae **línea y columna**; empieza por ahí.

## Precedencia de configs (relación con la nota 04)
`dbt_project.yml` < properties `.yml` < `config()` en el SQL. En esta prueba, `config: materialized: table` del YAML pisó el valor por defecto. Ver [04-materializaciones.md](04-materializaciones.md).

## Trampas del examen
- La **sangría** es sintaxis en YAML: un espacio de más cambia el significado.
- Los **tabuladores** no están permitidos para sangrar.
- Un nombre de test mal escrito no se detecta en `parse`, solo al **ejecutar**.
- Un archivo `.yml` puede llamarse como quieras; dbt lo lee igual.
- El SQL del modelo manda lo que **hace**; el YAML manda cómo se **configura y documenta**.
- `profiles.yml` no se versiona con credenciales reales; el de este repo solo apunta a un archivo local.

## Dudas abiertas
- ¿Desde qué versión se llama `data_tests` en vez de `tests`?
- ¿Cómo se anclan y reutilizan bloques con anclas YAML (`&` y `*`)? (_no probado_)

## Preguntas de repaso
1. ¿Qué diferencia hay entre `dbt_project.yml` y un `schema.yml` de propiedades?
2. ¿Por qué un tabulador rompe un archivo YAML?
3. ¿Qué config gana: la del YAML de properties o `config()` en el SQL?
4. ¿Cuándo detecta dbt un test mal escrito: en `parse` o al ejecutarlo?
5. ¿Qué bloque declara las tablas crudas y con qué función se usan?
