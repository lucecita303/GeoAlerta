# GeoAlerta IA | Especificación de requisitos

**Versión:** 1.0 de la especificación del piloto · **Ámbito:** Monteadentro, Pamplona, Norte de Santander.

## 1. Objetivo y alcance

Preparar una demostración reproducible que permita examinar una capa de susceptibilidad a deslizamientos, si existe una evaluación espacial y trazabilidad suficientes. La comparación histórica de imágenes es un análisis separado: un cambio visible de cobertura no prueba por sí solo la causa del movimiento. La cobertura del piloto se limitará al sector verificable y a las celdas documentadas.

**Personas usuarias.** El equipo técnico genera y comprueba el mapa; el público de la feria lo consulta; estudiantes y habitantes pueden interpretar qué se observó y qué requiere verificación. No se recogen datos personales en el visor.

**Exclusiones.** Alertas tempranas, pronósticos con fecha, decisiones de movilidad o evacuación, validación geotécnica en campo, publicación de ubicaciones de hogares, perfiles de usuario y aplicación completa. Una puntuación baja no garantiza estabilidad.

## 2. Requisitos funcionales

| ID | Requisito | Evidencia de aceptación |
| --- | --- | --- |
| RF-01 | Generar un HTML a partir de un CSV que cumpla el [contrato de predicciones](docs/contrato-datos.md). | Un CSV válido con metadatos no vacíos en UTF-8 genera un HTML con puntuaciones sin modificar los insumos. |
| RF-02 | Validar el esquema y las celdas antes de visualizar. | Un archivo con columnas incorrectas, coordenadas fuera de rango, bloque vacío, registros duplicados o puntuación inválida no se presenta como resultado válido. |
| RF-03 | Mostrar la zona de referencia y, cuando se dispone de él, un límite piloto validado. | Sin GeoJSON, el mapa no dibuja un límite supuesto. Con un GeoJSON válido, se visualiza una capa diferenciada de las puntuaciones. |
| RF-04 | Explicar la escala de susceptibilidad y las limitaciones dentro del mapa. | La leyenda distingue una puntuación de una alerta; el mapa hace visible la advertencia de uso académico. |
| RF-05 | Permitir revisar el visor sin predicciones. | Sin CSV, se abre la vista municipal de referencia sin celdas coloreadas. Con `--strict`, la ausencia de predicciones se reporta como error. |
| RF-06 | Documentar el origen y las condiciones de cada corrida. | En la entrega con resultados constan fecha de imágenes y eventos, procedencia de etiquetas, resolución, reglas de bloques, versión del modelo y fuentes en `metadata.md` y documentos vinculados. |
| RF-07 | Separar predicción, validación y observación histórica. | Las gráficas y métricas verificadas corresponden a la misma corrida del mapa; las imágenes posteriores al evento se emplean únicamente para análisis histórico del mismo evento. |

## 3. Requisitos no funcionales

- **RNF-01. Reproducibilidad.** Generación local mediante CLI, con rutas documentadas. El HTML no requiere desplegar un servidor propio. El mapa base puede necesitar internet.
- **RNF-02. Comprensión.** Títulos y advertencias en español. Las puntuaciones se explican con texto y escala numérica; el color por sí solo no define el significado.
- **RNF-03. Trazabilidad.** No se publican resultados sin fuente, fecha o versión. Los artefactos sintéticos para probar código se mantienen fuera de la presentación de resultados.
- **RNF-04. Uso responsable.** Solo publicar capas autorizadas y agregadas cuando haga falta. Evitar identificadores personales, direcciones, secretos y datos geográficos restringidos.
- **RNF-05. Validación espacial.** No mezclar celdas vecinas al azar. Agrupar laderas o eventos completos; ajustar transformaciones dentro de entrenamiento y documentar cualquier fold sin ambas clases.

## 4. Criterio de entrega científica

Antes de mostrar el modelo, verificar: insumos anteriores al evento, etiquetas justificadas, ambas clases en las particiones utilizables, evaluación por bloques, métricas asociadas al modelo elegido y coincidencia de predicciones con la cuadrícula. La validación automática del visor no certifica la procedencia ni el diseño científico. Si falla una condición esencial, mostrar únicamente los insumos confirmados, la vista de referencia y el plan de validación. **Sin datos no equivale a sin susceptibilidad.**

| Impacto a evaluar | Indicador propuesto |
| --- | --- |
| Social | Participantes que localizan un camino conocido y explican una duda relevante del mapa. |
| Ambiental | Hectáreas de cambio de cobertura, únicamente si la comparación histórica y su método de medición son válidos. |
| Educativo | Diferencia entre respuestas correctas antes y después de distinguir observación, hipótesis y causa verificada. |

Estos indicadores son objetivos de evaluación, no resultados obtenidos.
