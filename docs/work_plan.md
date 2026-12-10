# Plan de trabajo e integración

**Objetivo de entrega:** mostrar qué se puede afirmar sobre el piloto de Monteadentro, con evidencia rastreable y limitaciones visibles.

| Orden | Frente | Recibo para integrar | Validación rápida |
| --- | --- | --- | --- |
| 1 | Ingeniería de datos | `dataset.csv`, `grid.csv`, `metadata.md` y límite/capas autorizados si están disponibles. | Verificar fuentes, fechas, esquema, CRS, etiqueta y bloques. |
| 2 | Análisis exploratorio | Notebooks 03–05, `results/figures/` y lista de variables candidatas. | Verificar que las gráficas identifiquen conjunto, variables, unidades y clases. |
| 3 | Modelado y validación | Notebooks 06–07, `results/metrics/metrics.csv`, predicciones y versión del modelo. | Relacionar métricas con los folds, el modelo y la cuadrícula usados. |
| 4 | Integración y visualización | README, SRS, wiki, notebook 08, `results/maps/` y presentación. | Abrir el mapa, revisar leyenda, evidencia y relato de la demostración. |

La integración fija en la documentación el estado de cada archivo: **recibido**, **validado** o **pendiente**. La publicación de resultados queda condicionada a completar las comprobaciones indicadas en la [especificación](SRS.md).

## Lista de cierre

- [ ] Verificar que coordenadas, bloques y predicciones corresponden a la cuadrícula aprobada.
- [ ] Registrar el periodo y las fuentes para cada capa incluida, con sus permisos de publicación.
- [ ] Incorporar solo gráficas y métricas verificadas, con unidades, modelo y corrida.
- [ ] Generar el HTML y comprobar que la leyenda, las capas y las advertencias abren en un navegador.
- [ ] Ensayar: ubicar el piloto, explicar el significado de la puntuación y decir qué queda sin verificar.
- [ ] Si faltan datos o validación, ensayar la versión sin predicciones y presentarla como tal.

**Guion de contingencia:** abrir el mapa base, nombrar el informe que documenta el caso, explicar las fuentes y los controles de calidad y cerrar con el siguiente paso verificable. No inventar puntos, resultados ni métricas para completar las diapositivas.
