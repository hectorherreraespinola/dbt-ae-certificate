# ADLC — Analytics Development Lifecycle

**Fuente:** conocimiento general sobre el concepto de dbt Labs (**no verificado contra un texto oficial**; contrastar con el material del curso) · **Fecha:** 2026-12-18
**Fase del mapa:** contexto general (Fase 0 / Fase 8)

## Idea central
- El ADLC aplica a los datos y analítica el mismo enfoque que el SDLC (ciclo de vida de desarrollo de software): un **proceso continuo y repetible** para planear, construir, probar, desplegar y mantener activos analíticos (modelos, métricas, dashboards).
- Es un **ciclo**, no una línea recta: lo que se observa y se descubre en producción alimenta la siguiente planificación.

## Etapas
Planear → Desarrollar → Probar → Desplegar → Operar → Observar → Descubrir → Analizar (y vuelta a Planear).

| Etapa | Qué implica | Dónde aparece en dbt / nuestro mapa |
|---|---|---|
| Plan | Definir qué construir y con qué requisitos | Estructura del proyecto, convenciones (Fase 1) |
| Develop | Escribir transformaciones | Modelos, macros, packages (Fase 1) |
| Test | Validar calidad y lógica | Generic, singular y unit tests (Fase 2) |
| Deploy | Llevar a producción con CI/CD | Jobs, Slim CI, entornos (Fase 8) |
| Operate | Ejecutar y programar | Jobs programados, `retry`, `clone` (Fases 7–8) |
| Observe | Monitorear ejecuciones y frescura | `run_results`, source freshness (Fase 2) |
| Discover | Encontrar y entender los datos | Docs, lineage, exposures (Fase 3) |
| Analyze | Consumir el dato para decisiones | Marts, exposures, Semantic Layer (Fases 3 y 9) |

## Relación con lo que ya estudiamos
- Es el marco que une **ELT** ([01-elt-vs-etl.md](01-elt-vs-etl.md)) con las prácticas de ingeniería: control de versiones, testing, CI/CD y documentación.
- Las fases de dbt del mapa cubren casi todas las etapas del ciclo.

## Trampas del examen
- ADLC es un concepto de **proceso**, no una funcionalidad ni un comando de dbt.
- Es un **ciclo continuo**: no termina en "Deploy".

## Dudas abiertas
- Confirmar la lista exacta de etapas y su nombre oficial en el material del curso o la study guide v1.11.
- Ver si el examen pregunta ADLC de forma directa o solo como contexto.

## Preguntas de repaso
1. ¿En qué se parece el ADLC al SDLC?
2. ¿Por qué se representa como ciclo y no como línea?
3. ¿Qué etapas cubren los tests de dbt y los jobs de CI/CD?
