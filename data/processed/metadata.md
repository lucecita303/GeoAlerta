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

grid.csv tiene ocho columnas y dataset.csv el mismo encabezado más landslide. El dataset tiene 0 positivos y 0 muestras de comparación. En la búsqueda previa las capas 1, 3, 5 y 7 de [SIMMA](https://srvags.sgc.gov.co/arcgis/rest/services/SIMMA/Capas_Principales/MapServer) devolvieron cero candidatos para el rectángulo del piloto. La primera observación y el contorno verificable de cada evento siguen pendientes. La escena tampoco está confirmada como previa a los eventos. No hay predicciones ni métricas de validación.

Javier puede probar lectura, tipos, rangos, selección de los cinco predictores y agrupación por block_id. Antes de ajustar modelos, incorporar etiquetas abiertas verificables y muestras de comparación justificadas, agrupar eventos completos, revisar fechas y contar eventos y ambas clases por partición. Las coordenadas y block_id se excluyen de X.
