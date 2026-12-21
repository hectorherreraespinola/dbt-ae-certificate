# Marcos de modelado de datos (Kimball, Data Vault, Medallion, normalizado vs desnormalizado)

**Fuente:** lista de temas del curso (pegada por el usuario) + conocimiento general. **Todo el contenido conceptual es de memoria y no está verificado contra el material del curso ni la doc de dbt.** Los ejemplos de SQL no se ejecutaron. · **Fecha:** 2026-12-20
**Fase del mapa:** 9 (Conceptos de data modeling: Kimball, grain, SCD, normalización) y 1 (capas)

## Idea central
Un **marco de modelado** es una forma de organizar las tablas del warehouse. dbt no impone ninguno: transforma datos dentro del warehouse (ELT, ver [01-elt-vs-etl.md](01-elt-vs-etl.md)) y sirve para implementar cualquiera de ellos.

## Normalizado vs desnormalizado
| | Normalizado | Desnormalizado |
|---|---|---|
| Idea | Cada dato vive **en un solo lugar**; muchas tablas pequeñas unidas por claves | Datos **repetidos** en tablas anchas para evitar joins |
| Ventaja | Menos redundancia, actualizar un dato es simple, integridad | Consultas más simples y rápidas para análisis |
| Desventaja | Muchos joins para analizar | Redundancia; si un dato cambia hay que reconstruir |
| Típico de | Sistemas operacionales (OLTP) | Capas de análisis (marts, OLAP) |

Ejemplo: `customers` y `orders` separadas son normalizadas. Una tabla `fct_orders` con el nombre del cliente copiado en cada fila es desnormalizada.

En dbt: las fuentes llegan normalizadas desde el sistema operacional, y los **marts** se desnormalizan para análisis.

## Kimball (modelo dimensional)
Organiza el análisis en **hechos** y **dimensiones** (esquema en estrella):
- **Hecho (`fct_`):** eventos o medidas del negocio (pedidos, pagos). Tiene claves a dimensiones y valores numéricos.
- **Dimensión (`dim_`):** contexto descriptivo (clientes, productos, fechas).
- **Grain (granularidad):** lo que representa **una fila** del hecho. Hay que decidirlo primero (p. ej. una fila por pedido o una por línea de pedido). Un mal grain provoca duplicados en los joins.
- **SCD (Slowly Changing Dimensions):** cómo manejar dimensiones que cambian. El tipo 2 guarda historial con fechas de vigencia; en dbt se implementa con **snapshots** (`dbt_valid_from` y `dbt_valid_to`).

En dbt, es el patrón más directo: `staging` → `intermediate` → `marts` con `fct_` y `dim_` (ver [07-nomenclatura.md](07-nomenclatura.md)). Es el enfoque que seguiremos en `ecommerce_dbt`.

```
dim_customers ◄── fct_orders ──► dim_products
                      │
                      └──► dim_dates
```

## Data Vault 2.0
Pensado para integrar **muchas fuentes** con historial completo y auditoría. Separa tres tipos de tablas:
| Tabla | Contiene |
|---|---|
| **Hub** | Las **claves de negocio** únicas (cliente, producto) |
| **Link** | Las **relaciones** entre hubs (cliente–pedido) |
| **Satellite** | Los **atributos descriptivos** y su historial, con fecha de carga |

- Ventaja: absorbe cambios en las fuentes sin rehacer el modelo y conserva todo el historial.
- Costo: más tablas y más joins; suele requerir una capa posterior (marts) para el análisis.
- En dbt se implementa con paquetes (el curso lo trata con dbt; no sé qué paquete usa, _sin verificar_).

## Arquitectura Medallion
Organiza los datos en **capas de calidad creciente**:
| Capa | Contenido | Equivalente en dbt |
|---|---|---|
| **Bronze** | Datos crudos, tal cual llegan | `sources` (`raw.*`) |
| **Silver** | Datos limpios, tipados, integrados | `staging` + `intermediate` |
| **Gold** | Datos listos para negocio y análisis | `marts` |

Es una forma de **nombrar las capas**, no un modelo de tablas: dentro de Gold puedes usar Kimball. Tiene origen en el ecosistema Databricks y las equivalencias con las capas de dbt son una analogía.

## Cómo se relacionan
| Marco | Responde a | Nivel |
|---|---|---|
| Normalizado / desnormalizado | ¿Cuánta redundancia tolero? | Diseño de tablas |
| Kimball | ¿Cómo modelo para análisis? | Diseño de tablas |
| Data Vault | ¿Cómo integro muchas fuentes con historial? | Diseño de tablas |
| Medallion | ¿Cómo organizo la calidad por capas? | Organización por capas |

Se pueden **combinar**: Medallion para las capas y Kimball en Gold.

## En nuestro proyecto
- `raw.*` (jaffle_shop y stripe) = bronze, normalizado.
- `stg_*` = silver; `fct_` y `dim_` = gold con Kimball.
- Para historial de clientes: un **snapshot** (SCD tipo 2).

## Trampas del examen
- Kimball: define el **grain antes** de elegir columnas.
- Hecho = eventos/medidas; dimensión = contexto descriptivo.
- Medallion es de **organización por capas**, Kimball es de **forma de las tablas**: no compiten.
- Desnormalizar mejora la lectura, no la integridad.
- En dbt, SCD tipo 2 = snapshots.

## Dudas abiertas
- ¿Qué parte de Data Vault y Medallion entra al examen? Revisar la study guide v1.11.
- ¿Qué paquete de dbt se usa para Data Vault?

## Preguntas de repaso
1. ¿Qué es el grain y por qué se decide primero?
2. ¿Qué diferencia hay entre un hub, un link y un satellite?
3. ¿A qué capas de dbt equivalen bronze, silver y gold?
4. ¿Por qué los marts suelen estar desnormalizados?
5. ¿Qué herramienta de dbt implementa una dimensión de cambio lento tipo 2?
