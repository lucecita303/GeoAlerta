# GeoAlerta IA | Propuesta para la Feria de Inteligencia Artificial

**Piloto:** vereda Monteadentro, Pamplona, Norte de Santander.  
**Pregunta:** ¿qué sectores conviene priorizar para revisión por susceptibilidad a deslizamientos?

La presentación explica el problema, los datos, el diseño y el resultado previsto. El visor actual abre una vista municipal de referencia. La capa de susceptibilidad se incorporará cuando exista un modelo evaluado con eventos independientes. La propuesta no estima cuándo ocurrirá un evento ni emite alertas.

## Área de estudio

El [GeoJSON de referencia](https://github.com/lucecita303/GeoAlerta/blob/78595c2dd3e7fee55f7c2794424fa8ba94a5de46/data/processed/pilot_boundary.geojson) corresponde a **Monteadentro, código 54518021**, de la [capa Veredas DANE 2019 publicada por IDEAM](https://visualizador.ideam.gov.co/gisserver/rest/services/Entidades_Territoriales/FeatureServer/3). El registro de la capa indica fuente POT y vigencia 2003; el nombre de la capa no implica que el perímetro se haya levantado en 2019.

Los valores se obtuvieron al tomar los mínimos y máximos de los vértices del GeoJSON. El archivo guarda los vértices como **longitud, latitud** en WGS84; para formar la cuadrícula, el equipo trabajó en **UTM 18N (EPSG:32618)** con paso de **30 m** y exportó los centros a WGS84. Véanse los [metadatos](https://github.com/lucecita303/GeoAlerta/blob/78595c2dd3e7fee55f7c2794424fa8ba94a5de46/data/processed/metadata.md).

| Extremo de la vereda | Mínimo | Máximo |
| --- | ---: | ---: |
| Latitud (°) | 7.32012 | 7.36434 |
| Longitud (°) | −72.68563 | −72.65050 |

Este recuadro no sustituye al polígono de la vereda ni identifica la corona, el pie o el punto de inicio del deslizamiento.

## Evidencia disponible y siguiente paso

| Componente | Qué se puede mostrar hoy | Qué sigue |
| --- | --- | --- |
| Datos | [4.804 celdas ambientales en 39 bloques provisionales](https://github.com/lucecita303/GeoAlerta/blob/78595c2dd3e7fee55f7c2794424fa8ba94a5de46/data/processed/metadata.md). Variables: elevación, pendiente, vegetación (NDVI), humedad vegetal (NDMI) y suelo expuesto (BSI). | Verificar fechas, coordenadas del origen y grupos de los eventos. Los bloques provisionales no equivalen a laderas independientes. |
| Exploración | [Histogramas](https://github.com/lucecita303/GeoAlerta/blob/5c6af0043dd4f6e47fce7b3a922253fa43966cfc/resultados/graficas/02_histogramas.png), [correlaciones y PCA](https://github.com/lucecita303/GeoAlerta/blob/5c6af0043dd4f6e47fce7b3a922253fa43966cfc/resultados/justificacion_variables.md). | Evaluar diferencias entre clases cuando haya etiquetas. La varianza explicada por el PCA no es desempeño predictivo. |
| Modelo | [Código preliminar](https://github.com/lucecita303/GeoAlerta/blob/65d5b289409fd8236bc0a0d713c052492310b8a4/geoalerta/ml.py) para comparar regresión logística con ElasticNet, XGBoost y CatBoost y separar bloques con GroupKFold. | Antes de comparar, confirmar suficientes eventos y muestras de referencia en laderas distintas. Reportar Average Precision (AP), precisión, recall y F1 por partición; ROC-AUC como complemento. Hoy no se presentan métricas reales del modelo. |
| Visor | [HTML de referencia](../results/maps/geoalerta.html). Muestra el contexto del piloto, las fuentes y las limitaciones. | Incorporar las capas ambientales trazables y, solo tras la evaluación espacial, el mapa de susceptibilidad relativa con leyenda y metadatos. |

## Cómo acotar la búsqueda del origen

1. El [seguimiento de la Alcaldía](https://pamplona-nortedesantander.gov.co/Transparencia/InformesdeGestion/1.%20INFORME%20T%C3%89CNICO%20FINANCIERO%20AVANCE%20PDM%20-%20I%20SEM.2026%20PAMPLONA.pdf#page=83) documenta un proceso de remoción en masa en la vereda. Un [reporte del 9 de octubre de 2025](https://caracol.com.co/2025/10/09/alerta-por-fenomeno-de-remocion-en-masa-en-pamplona/) sitúa el talud cerca de la quebrada El Piñuela, sin precisar su origen.
2. En QGIS, verificar el trazado de la quebrada y compararlo con el relieve y el color natural de dos escenas Sentinel-2 L2A: [1 de septiembre de 2025](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18NYP_20250901_1_L2A) y [5 de noviembre de 2025](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_18NYP_20251105_0_L2A). Entre siete escenas revisadas, este par ofreció el mayor solapamiento local: aproximadamente el **49 % de los píxeles de 20 m** dentro de la vereda quedaron como vegetación o suelo visible en ambas máscaras SCL (clases 4 y 5). Es cobertura comparable, no precisión de localización. La primera imagen precede al reporte, no necesariamente al inicio del movimiento.
3. Si el relieve, el drenaje y el cambio observado coinciden, dibujar un **polígono candidato**, guardar su fuente y fecha, y contrastarlo con un informe técnico o imágenes de mayor resolución. No registrar el centroide ni un punto de afectación en la vía como etiqueta positiva del origen. El [expediente SECOP 328/2025](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.9005967) es una pista documental; no se verificaron coordenadas en sus anexos.

## Guion breve

> Delimitamos el piloto y caracterizamos el terreno con datos reales. Proponemos cruzar imágenes, relieve y drenaje para ubicar sectores que merecen revisión. Antes de entrenar y publicar un mapa de susceptibilidad, confirmaremos el origen de los eventos y evaluaremos el modelo en laderas que no haya visto.
