# Nomenclatura de modelos (stg_, int_, fct_, dim_)

**Fuente:** guía de dbt *How we structure our dbt projects* (de memoria, **sin verificar contra la doc actual**) + artículo [Stakeholder-friendly model names](https://docs.getdbt.com/blog/stakeholder-friendly-model-names) (leído) + el archivo `stg_jaffle_shop__customer.sql` del ejercicio del curso · **Fecha:** 2026-12-18
**Fase del mapa:** 1 (Project structure y convenciones de nombres)

## Idea central
El nombre del archivo es el nombre del modelo, y debe decir **en qué capa está, de qué fuente viene y qué contiene**. dbt no obliga a ninguna convención: es una práctica recomendada que hace el DAG legible.

## Anatomía de `stg_jaffle_shop__customer`
```
stg _ jaffle_shop __ customer
│     │             │  └─ entidad (la tabla de origen)
│     │             └──── doble guion bajo: separa fuente de entidad
│     └────────────────── fuente (sistema de origen)
└──────────────────────── prefijo de capa (staging)
```
- **Un guion bajo (`_`)** une palabras dentro de un mismo concepto (`jaffle_shop`).
- **Doble guion bajo (`__`)** separa **fuente** de **entidad**. Así se distingue `jaffle_shop` + `customer` de un nombre compuesto.
- Todo en minúsculas y `snake_case`.

## Prefijos por capa
| Capa | Prefijo | Patrón | Ejemplo | Rol |
|---|---|---|---|---|
| Staging | `stg_` | `stg_[fuente]__[entidad]` | `stg_stripe__payments` | 1:1 con la fuente: renombrar, castear, limpiar. Sin joins |
| Intermediate | `int_` | `int_[entidad]s_[verbo]s` | `int_orders_payments_joined` | Pasos de lógica entre staging y marts |
| Marts: hechos | `fct_` | `fct_[entidad]` | `fct_orders` | Eventos o transacciones (pedidos, pagos) |
| Marts: dimensiones | `dim_` | `dim_[entidad]` | `dim_customers` | Entidades descriptivas (clientes, productos) |

La guía de dbt recomienda nombrar las entidades en **plural** (`customers`, `payments`). El ejercicio del curso usa singular (`customer`). Lo importante es **ser consistente** dentro del proyecto.

## Aplicado a nuestros datos
| Tabla cruda | Modelo staging |
|---|---|
| `raw.jaffle_shop.customers` | `stg_jaffle_shop__customers` |
| `raw.jaffle_shop.orders` | `stg_jaffle_shop__orders` |
| `raw.stripe.payment` | `stg_stripe__payments` |

Después: `int_orders_payments_joined` → `fct_orders` y `dim_customers`.

## Nombres pensados para quien consume los datos
**Fuente:** [Stakeholder-friendly model names](https://docs.getdbt.com/blog/stakeholder-friendly-model-names), Pat Kearns (dbt Labs), 17 de mayo de 2022. Resumen leído del artículo.

**Regla central:** *"Assume your end-user will have no other context than the model name."* (Asume que quien usa el dato no tiene más contexto que el nombre del modelo.)
- Carpetas, schemas y documentación pueden dar contexto, pero **no siempre llegan**. El nombre del modelo sí aparece siempre: en la base de datos, en la herramienta de BI y como nodo del DAG.
- Los que consumen son analistas de BI, ingenieros de analítica y revisores de PR. Cada uno ve distinto: un analista en un desplegable de BI solo ve nombre y schema.
- Ejemplo del artículo: un desplegable con `analytics.order`, `analytics.orders` y `analytics.orders_new`, donde nadie sabe cuál es el correcto, frente a una fuente de verdad clara como `core.dim_orders`.

**Recomendaciones**
1. **Mete la información en el nombre con un patrón acordado.** "Practice verbosity in a reproducible way. Extra characters in a name are free." Equivocarse de objeto cuesta mucho más.
2. **Formato:** `<tipo/etapa_dag>_<fuente/tema>__<contexto_adicional>`, de lo **más general a lo más específico**.
   - **Tipo/etapa:** `stg_`, `int_` marcan piezas internas; `fct_`, `dim_` marcan salidas para análisis. **No declares la materialización en el prefijo**, para poder cambiarla sin renombrar el modelo.
   - **Fuente/tema:** contexto verboso del contenido y del sistema de origen (ejemplo del artículo: `stripe__payments`).
   - **Contexto adicional:** sufijo para variantes, como `__daily` o `__pivoted`. Va al final para que modelos relacionados queden juntos en orden alfabético: `fct_paid_orders` y `fct_paid_orders__daily`.
3. **Carpetas y schemas son secundarios**: no están en todos los puntos de acceso.

**Ojo con una diferencia:** en el patrón del artículo el doble guion bajo **precede al contexto adicional** (`fct_paid_orders__daily`), mientras que la explicación de arriba (de mi memoria de la guía de estructura) lo usa para **separar fuente de entidad** (`stg_stripe__payments`). El propio artículo muestra `stripe__payments` en la parte de fuente/tema, y no pude resolver la tensión solo con el resumen. **Pendiente:** leer el texto original y la guía *How we structure our dbt projects* para confirmar. Para el proyecto, lo importante es ser consistente.

## Carpetas (de memoria, sin verificar)
```
models/
  staging/
    jaffle_shop/
      _jaffle_shop__sources.yml
      _jaffle_shop__models.yml
      stg_jaffle_shop__customers.sql
    stripe/
  intermediate/
  marts/
```
- Staging se agrupa **por fuente**; marts, **por área de negocio**.
- Los `.yml` empiezan con `_` para que queden arriba en el explorador.

## Por qué importa
- Se ve la capa y el origen con solo leer el nombre en el DAG o en `dbt ls`.
- Permite seleccionar por capa: `dbt build --select staging` o `--select stg_stripe__*` (el segundo patrón, sin probar).
- Se pueden fijar materializaciones por carpeta en `dbt_project.yml` (ver [04-materializaciones.md](04-materializaciones.md)).

## Trampas del examen
- La convención **no la impone dbt**: no falla si no se sigue.
- Staging es **1:1** con la fuente: un modelo staging por tabla fuente y sin joins.
- `stg_` y `int_` suelen ser internos; `fct_` y `dim_` son lo que consumen los analistas.

## Dudas abiertas
- Confirmar patrones y carpetas exactos en la guía oficial de estructura de proyectos.
- Resolver el uso del doble guion bajo (fuente/entidad frente a contexto adicional), ver la sección del artículo.

## Preguntas de repaso
1. ¿Qué separa el doble guion bajo en `stg_stripe__payments`?
2. ¿Por qué staging debe ser 1:1 con la fuente?
3. ¿Qué diferencia hay entre un modelo `fct_` y uno `dim_`?
4. ¿Dónde pondrías la lógica que une pedidos con pagos antes del mart?
5. Según el artículo, ¿por qué el prefijo no debe indicar la materialización?
6. ¿Por qué el contexto adicional (`__daily`) va al final del nombre?
