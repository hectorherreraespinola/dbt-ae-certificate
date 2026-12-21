# Modularidad

**Fuente:** texto del material del curso (pegado por el usuario), idea de modularidad en analítica · **Fecha:** 2026-12-18
**Fase del mapa:** 1 (Developing dbt models) · Curso: *Refactoring SQL for Modularity*

## Idea central
Si tú y un colega hacen análisis sobre los ingresos de la empresa, ambos deben partir de **los mismos datos de entrada**. Copiar y pegar la lógica no es buena práctica: si la definición del conjunto de datos cambia, hay que actualizarla **en todos los sitios** donde se copió.

En cambio, trata el **esquema de un conjunto de datos como su interfaz pública**: crea tablas, vistas u otros conjuntos de datos que expongan un esquema **consistente** y que puedan modificarse cuando cambie la lógica de negocio.

## Cómo se ve en dbt
| Principio | En dbt |
|---|---|
| Una sola definición, muchos usos | Un modelo (`stg_orders`) que otros consumen con `{{ ref('stg_orders') }}` |
| Esquema como interfaz pública | Columnas y nombres estables en los modelos expuestos (marts); luego contracts y access (Fase 4) |
| Cambiar en un solo lugar | Se edita el modelo base y todos los dependientes lo heredan al correr `dbt build` |
| Evitar copiar y pegar | Modelos intermedios, macros para lógica repetida (ver [05-macros.md](05-macros.md)) |
| Capas con rol claro | staging → intermediate → marts |

## Ejemplo en nuestro proyecto
- `customers.sql` mezcla `customers`, `orders` y los agregados en un solo archivo con CTEs.
- Versión modular: `stg_customers` y `stg_orders` (1:1 con la fuente) y un modelo final que haga `ref()` a ambos. Si cambia la definición de "pedido", se cambia **solo** `stg_orders`.

## Trampas del examen
- Modularidad ≠ muchos modelos por tenerlos: cada modelo debe tener un propósito claro.
- `ref()` es lo que crea las dependencias y el DAG; copiar el SQL no las crea.
- Una materialización `ephemeral` puede dar modularidad sin crear objetos (ver [04-materializaciones.md](04-materializaciones.md)).

## Dudas abiertas
- ¿Cuándo conviene partir un modelo en dos y cuándo es sobre-modularizar?

## Preguntas de repaso
1. ¿Por qué copiar y pegar lógica entre análisis es un problema?
2. ¿Qué significa tratar el esquema de un modelo como su "interfaz pública"?
3. ¿Qué función de dbt crea la dependencia entre dos modelos?
