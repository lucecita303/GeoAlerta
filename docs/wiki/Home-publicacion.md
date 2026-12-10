# Wiki de GeoAlerta IA

GeoAlerta IA es un piloto universitario sobre susceptibilidad a deslizamientos en Monteadentro, Pamplona, Norte de Santander. Esta página reúne la documentación para integrar, generar y explicar la demostración.

## Empieza aquí

- [README e instalación](https://github.com/lucecita303/GeoAlerta/blob/aura/integracion/README.md)
- [Requisitos y alcance (SRS)](https://github.com/lucecita303/GeoAlerta/blob/aura/integracion/docs/SRS.md)
- [Arquitectura](https://github.com/lucecita303/GeoAlerta/blob/aura/integracion/docs/methodology.md)
- [Contrato de intercambio](https://github.com/lucecita303/GeoAlerta/blob/aura/integracion/docs/contrato-datos.md)
- [Plan de integración y revisión](https://github.com/lucecita303/GeoAlerta/blob/aura/integracion/docs/work_plan.md)

## Preguntas frecuentes

**¿Qué significa la puntuación del visor?** Es una medida relativa del modelo en una escala entre 0 y 1, si hay una corrida válida. No dice cuándo ocurrirá un evento ni es una alerta oficial.

**¿Qué significa una zona sin color?** Puede faltar cobertura o una predicción válida. La ausencia de puntuación no demuestra que el terreno sea estable.

**¿El piloto ya tiene predicciones verificadas?** Un mapa base sin puntuaciones muestra únicamente el contexto. Un mapa con resultados debe identificar sus archivos de origen y las condiciones de evaluación.

**¿Cómo se evita que el modelo memorice la zona?** Se separan laderas o bloques espaciales completos y se ajustan las transformaciones solo en entrenamiento. Las coordenadas y los bloques sirven para ubicar y separar datos; no entran como predictores.

**¿Qué se muestra si no hay datos suficientes?** El contexto documentado y el método propuesto. Las pruebas sintéticas verifican el software, no el terreno.
