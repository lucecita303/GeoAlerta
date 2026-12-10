# Metodología y arquitectura de GeoAlerta IA

El procesamiento geoespacial, el análisis, el entrenamiento y el visor se conectan mediante archivos con formatos acordados. El visor **no entrena** ni calcula índices satelitales.

```mermaid
flowchart LR
    F["Fuentes y delimitación verificable"] --> P["Alineación, índices y etiquetas"]
    P --> D["dataset.csv + metadata.md"]
    P --> G["grid.csv"]
    G --> E["EDA y variables candidatas"]
    D -. "clases cuando haya etiquetas" .-> E
    D --> T["Entrenamiento y evaluación por bloques"]
    E --> T
    T --> M["results/metrics/ + models/"]
    T --> I["Inferencia en la cuadrícula"]
    G --> I
    I --> R["predictions.csv"]
    R --> V["Visor Folium"]
    L["Límite GeoJSON opcional"] --> V
    D -. "metadatos" .-> V
    V --> H["Mapa HTML"]
    M --> S["Presentación científica"]
    H --> S
```

| Componente | Decisión principal | Resultado |
| --- | --- | --- |
| Datos | Máscara de nubes/sombras, imágenes anteriores al evento, misma cuadrícula métrica; exportar centros WGS84. | Dataset y cuadrícula separados; procedencia y recuentos en metadatos. |
| Análisis | Explorar faltantes, desbalance, correlación y PCA; tomar sus resultados como hipótesis. | Notebook, figuras y variables candidatas para ablación. |
| Entrenamiento | Comparar regresión logística con ElasticNet, XGBoost y CatBoost; separar laderas/bloques completos con `GroupKFold`. | Métricas por fold, modelo y puntuaciones de la cuadrícula. |
| Visualización | Leer resultados del pipeline y distinguir límite, contexto y capa de puntuaciones; no dibujar datos no confirmados. | HTML de referencia sin datos o HTML con resultados trazables. |
| Comunicación | Mostrar el estado real de las fuentes y la validación. | Presentación y guion reproducible de la demostración. |

## Controles del flujo

- **Antes de entrenar:** revisar unicidad de celdas, rangos, etiquetas, fechas y grupos. Las coordenadas y `block_id` se conservan para georreferencia y partición, nunca como predictores.
- **Durante la evaluación:** ajustar imputación, escalado, PCA o selección de variables exclusivamente con entrenamiento de cada fold. Comprobar ambas clases y reportar perfiles de error y variabilidad. No calcular una métrica que requiera una clase ausente; dejar constancia del motivo.
- **Antes de visualizar:** el visor revisa esquema, valores y presencia de metadatos. La procedencia y las métricas se revisan por separado. Comprobar que coordenadas y `block_id` coinciden con el `grid.csv` aprobado. Un resultado real debe contar con metadatos y evaluación compatibles. La discretización visual de la escala, si se usa, es interpretativa, no un umbral oficial.
- **Sin insumos válidos:** dejar desactivada la capa correspondiente. El mapa base puede utilizarse para explicar el alcance, no para deducir estabilidad, riesgo o una fecha de ocurrencia.

## Fuentes de referencia

- [SIMMA, Geoportal del Servicio Geológico Colombiano](https://srvags.sgc.gov.co/PortalWeb/Elementos-web/Geoportal/sistema/index.html): inventario y catálogo de movimientos en masa. Cada registro que se use requiere revisión de fecha, localización y precisión.
- [Sentinel-2 Level-2A, Copernicus](https://documentation.dataspace.copernicus.eu/Data/Sentinel2.html): reflectancia superficial para índices espectrales y revisión de cobertura.
- [Copernicus DEM](https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html): referencia propuesta de elevación. Documentar el producto real usado; su superficie puede incluir vegetación y edificaciones.
- [DHIME, IDEAM](https://www.ideam.gov.co/dhime): precipitación como contexto si están disponibles estación y periodo compatibles. No es un predictor en el contrato inicial.
- [GroupKFold, scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html): partición por grupos no superpuestos.
- [Guía de Folium](https://python-visualization.github.io/folium/quickstart.html): generación de un mapa HTML.

## Secuencia reproducible

1. **01–02 · Datos.** Registrar fuentes y fechas, usar datos anteriores al evento
   para entrenamiento y alinear capas a una cuadrícula común.
2. **03–05 · Exploración.** Revisar nulos y desbalance. Explorar variables y PCA
   sin usar la partición de prueba para ajustar ninguna transformación.
3. **06–07 · Modelo.** Comparar regresión logística con ElasticNet, XGBoost y CatBoost
   con validación por bloques espaciales. Publicar Average Precision (AP), precisión, recall, F1 y ROC-AUC por partición, junto al identificador de la corrida. Separar eventos completos; comprobar ambas clases en entrenamiento y prueba. Ajustar umbrales o parada temprana sin usar la ladera reservada para evaluación.
4. **08 · Visor.** Cruzar coordenadas y bloque de las predicciones con `grid.csv`
   antes de presentar puntuaciones. Conservar el HTML de referencia sin datos
   como respaldo y generar otra salida para resultados verificados.

La comparación histórica de imágenes posteriores se reporta como observación,
separada de la evaluación y del entrenamiento. Véanse las [fuentes](references.md).
