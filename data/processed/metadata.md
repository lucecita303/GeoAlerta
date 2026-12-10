# GeoAlerta · Entrega preliminar v0 para Javier

**Monteadentro, Pamplona, Norte de Santander.** Hay 4804 celdas terrestres con los cinco predictores, de 11849 centros de celda interiores. El grid representa únicamente la superficie observable con este filtro y fecha.

## Insumos y procesamiento

- Límite de referencia DANE 2019, vereda 54518021, publicado por [IDEAM](https://visualizador.ideam.gov.co/gisserver/rest/services/Entidades_Territoriales/FeatureServer/3). Centros calculados en UTM 18N (EPSG:32618), paso de 30 m, exportados en WGS84.
- Escena S2B_18NYP_20250921_1_L2A, Sentinel-2 L2A de [Earth Search](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18NYP_20250921_1_L2A), 21/09/2025. B02, B04 y B08 a 10 m; B11 y SCL a 20 m. Muestreo del píxel más cercano al centro de cada celda. SCL 4 y 5; se excluyen agua, nubes, sombras, clases inciertas y señal ausente. Selección para terreno más estricta que el EDA que incluía agua. La máscara al centro no garantiza cobertura despejada en toda la celda.
- Para este COG con desplazamiento BOA ya aplicado, DN × 0,0001. NDVI = (NIR−rojo)/(NIR+rojo); NDMI = (NIR−SWIR)/(NIR+SWIR); BSI compara (SWIR+rojo) con (NIR+azul) por diferencia normalizada.
- [AWS Terrain Tiles, Skadi](https://s3.amazonaws.com/elevation-tiles-prod/skadi/N07/N07W073.hgt.gz), tesela N07W073, WGS84, 1 segundo de arco. Elevación en metros remuestreada por interpolación bilineal. Pendiente en grados mediante gradiente en cuadrícula métrica con margen exterior.
- Bloques provisionales de 600 × 600 m por división entera de las coordenadas UTM. Hay 39 bloques con predictores. Su independencia geomorfológica está pendiente de revisión.

Consulta de las fuentes: 2026-12-10. Revisar los términos de redistribución de cada producto antes de publicar.

## Estado para el pipeline

grid.csv tiene ocho columnas y dataset.csv el mismo encabezado más landslide. Dataset preliminar actualizado con cinco positivos aproximados y cinco muestras de comparación. Consultar el apartado Dataset preliminar de Pamplona para la hackatón. En la búsqueda previa las capas 1, 3, 5 y 7 de [SIMMA](https://srvags.sgc.gov.co/arcgis/rest/services/SIMMA/Capas_Principales/MapServer) devolvieron cero candidatos para el rectángulo del piloto. Las ubicaciones positivas son celdas de reporte aproximadas de Pamplona y los controles son de Monteadentro. No hay predicciones ni métricas de validación.

Javier puede probar lectura, tipos, rangos, selección de los cinco predictores y agrupación por block_id. Agrupar eventos completos y revisar conteos por fold. Hay tres grupos positivos independientes, por lo que la evaluación espacial es solo exploratoria. Las coordenadas y block_id se excluyen de X.

## Dataset preliminar de Pamplona para la hackatón

Se añadieron cinco positivos aproximados: la celda de 30 m que contiene cada coordenada reportada por SIMMA en los eventos 66371, 66392, 66415, 67429 y 67519. La etiqueta positiva significa “celda cercana a una ubicación reportada de deslizamiento”, no una delimitación confirmada de la cicatriz. Los reportes 66371, 66392 y 66415 comparten el bloque provisional PAM_R5505_PR70_71.

Se añadieron cinco celdas de comparación tomadas de grid.csv dentro de Monteadentro, con sus predictores válidos y distintas zonas. Son muestras sin evento registrado en los inventarios consultados, no áreas verificadas como estables. Su ubicación está en Monteadentro, mientras que los positivos cubren Pamplona, así que las diferencias geográficas y de fecha pueden afectar el ajuste. Interpretar las métricas como demostración exploratoria de hackatón, no como validación de desempeño predictivo.

Los predictores de los positivos corresponden a imágenes Sentinel-2 anteriores a las fechas de evento. Las muestras de comparación usan la escena del piloto del 21/09/2025. Se conserva esta asimetría temporal porque el objetivo del conjunto es una demostración rápida de compatibilidad con el pipeline, y debe describirse al presentar resultados.

