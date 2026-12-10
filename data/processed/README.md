# Intercambio de entregables

Entrega preliminar de Monteadentro. grid.csv contiene predictores observados y derivados; dataset.csv contiene únicamente el encabezado. Consultar metadata.md para cobertura, procedencia y estado de las etiquetas. Antes de agregar un
archivo al repo público, verifica su procedencia y su permiso de publicación.

| Archivo | Qué recibe el equipo |
| --- | --- |
| `dataset.csv` | Celdas etiquetadas (inventario y comparación), con predictores y bloque. |
| `grid.csv` | Celdas del piloto sin columna objetivo, para inferencia. |
| `metadata.md` | Fuentes, fechas, CRS, resolución, reglas de bloques y etiquetas. |
| `predictions.csv` | Coordenadas, bloque y puntuación de susceptibilidad. |
| `pilot_boundary.geojson` | Límite opcional del piloto en WGS84, con fuente documentada. |

No crear filas de relleno para que el visor muestre una capa. Si faltan datos,
la vista de referencia se genera igual. Consulta el [contrato](../../docs/contrato-datos.md).

Las métricas van en [results/metrics/](../../results/metrics/), no en datos procesados.
