# Contrato de intercambio | v1.0

Formatos de coordinación para el piloto. Los archivos de intercambio se colocan en `data/processed/`. El contrato define el formato, no certifica que el contenido ya exista.

## Esquemas CSV

UTF-8, separador coma, decimal punto, encabezado exacto y una observación por celda.

| Archivo | Encabezado |
| --- | --- |
| `dataset.csv` | `latitude,longitude,block_id,elevation,slope,ndvi,ndmi,bsi,landslide` |
| `grid.csv` | `latitude,longitude,block_id,elevation,slope,ndvi,ndmi,bsi` |
| `predictions.csv` | `latitude,longitude,block_id,susceptibility_score` |
| `results/metrics/metrics.csv` | `model,fold,average_precision,precision,recall,f1,roc_auc` |

| Campo | Tipo y dominio |
| --- | --- |
| `latitude`, `longitude` | Número finito en grados WGS84. Latitud de −90 a 90; longitud de −180 a 180. |
| `block_id` | Texto no vacío. Identificador de ladera o bloque espacial. No es predictor. |
| `elevation`, `slope` | Elevación en metros y pendiente en grados, de 0 a 90. |
| `ndvi`, `ndmi`, `bsi` | Índices de vegetación, humedad vegetal y suelo expuesto; rango [−1, 1]. |
| `landslide` | Entero: 1 = evento registrado; 0 = referencia sin evento registrado. La clase 0 no demuestra estabilidad. |
| `susceptibility_score` | Número finito de 0 a 1. Puntuación relativa, no probabilidad de ocurrencia en un periodo. |

## Validaciones de intercambio

1. No duplicar coordenadas ni dejar vacíos en coordenadas, bloque o etiqueta. Registrar predictores faltantes con campos vacíos, nunca imputarlos con cero antes de la evaluación.
2. Conservar una cuadrícula de referencia común, propuesta a 30 m. Documentar CRS proyectado, resolución efectiva, remuestreo y origen de las capas. Exportar centros a WGS84 para usar el visor.
3. Asegurar que cada predicción pertenezca a `grid.csv`; documentar cantidad de celdas válidas, descartadas y sin predicción. Si falta la métrica de un fold, dejarla vacía y explicar el motivo, sin inventar ceros.
4. Mantener juntos los registros del mismo evento o ladera y emplear datos previos a cada evento de entrenamiento. Excluir de los predictores las coordenadas y `block_id`.
5. Entregar `metadata.md` con enlaces y licencias, fechas y versiones, método de etiquetas y comparación, límite de estudio, reglas de grupos, cronología de imágenes, conteo por clase, faltantes, y modelo o corrida asociados.
6. Si existe `pilot_boundary.geojson`, comprobar que representa el límite acordado, con procedencia documentada y coordenadas WGS84 GeoJSON en orden longitud, latitud. Si no existe, no aproximarlo con un polígono ficticio.

No almacenar originales restringidos ni muestras ficticias junto a resultados reales.
