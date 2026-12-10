# GeoAlerta IA

Piloto académico de la Feria de Inteligencia Artificial 2026. Estudia la **susceptibilidad a deslizamientos** en la vereda Monteadentro, Pamplona (Norte de Santander), a partir de datos geoespaciales. El entregable de visualización es un mapa HTML navegable generado con Folium.

El [informe de gestión de la Alcaldía de Pamplona](https://pamplona-nortedesantander.gov.co/Transparencia/InformesdeGestion/1.%20INFORME%20T%C3%89CNICO%20FINANCIERO%20AVANCE%20PDM%20-%20I%20SEM.2026%20PAMPLONA.pdf#page=83) documenta el seguimiento de un proceso de remoción en masa en Monteadentro. El informe da contexto al piloto; no se usa para inventar coordenadas, fechas de inicio o etiquetas por celda.

## Estado de la entrega

El visor y la documentación pueden revisarse antes de recibir los datos. Las predicciones, el límite de la ladera y los resultados de evaluación se incorporan solo al contar con insumos trazables. **Si no hay predicciones verificadas, se presenta el mapa base y la metodología pendiente de validación.** El mapa base no muestra una zona clasificada.

El puntaje del modelo, si se publica, expresa susceptibilidad relativa en una escala de 0 a 1. No indica cuándo ocurrirá un deslizamiento ni permite decidir si un camino es seguro. Esta demostración no emite alertas ni reemplaza a las autoridades de gestión del riesgo.

## Generar el visor

Desde la raíz del repositorio, con Python instalado:

```bash
python -m pip install -r requirements.txt
python -m geoalerta.visor
```

Abre `artifacts/geoalerta.html` en el navegador. También puedes descargar el [HTML de referencia generado](artifacts/geoalerta.html) desde GitHub con **Download raw file**. Sin CSV de predicciones, el visor muestra una vista municipal de referencia, con el límite del piloto solo si hay un GeoJSON validado. Las teselas y los recursos que carga el mapa pueden requerir conexión a internet. Consulta `python -m geoalerta.visor --help` para las opciones de ejecución.

La ruta de intercambio acordada es `data/processed/`. Para indicar rutas explícitas:

```bash
python -m geoalerta.visor --predictions data/processed/predictions.csv --metadata data/processed/metadata.md --boundary data/processed/pilot_boundary.geojson --output artifacts/geoalerta.html
```

Incluye `--boundary` solo si tienes un GeoJSON validado. Cuando existe `predictions.csv`, se exige `metadata.md` no vacío y en UTF-8. El programa verifica estructura y presencia; el equipo verifica procedencia, calidad y autorización de publicación.

Para exigir predicciones durante la revisión final y correr las pruebas del visor:

```bash
python -m geoalerta.visor --strict
python -m unittest discover -s tests -v
```

No copies archivos de fuentes restringidas al repositorio público. Conserva la licencia, el enlace y la fecha de consulta de cada insumo.

## Rutas compartidas

| Ruta | Uso |
| --- | --- |
| [SRS.md](SRS.md) | Alcance, requisitos y criterios de aceptación. |
| [docs/arquitectura.md](docs/arquitectura.md) | Flujo de datos, separación entre componentes y manejo de fallos. |
| [docs/contrato-datos.md](docs/contrato-datos.md) | Encabezados y validaciones de intercambio. |
| [docs/plan-trabajo.md](docs/plan-trabajo.md) | Responsables por frente y orden de integración. |
| [docs/wiki/Home.md](docs/wiki/Home.md) | Contenido base de la wiki, versionado con el proyecto. |
| `data/processed/` | Entradas y salidas CSV, metadatos y límite opcional. |
| `notebooks/` | Candidatos de análisis exploratorio y entrenamiento cuando estén disponibles. |
| `artifacts/` | Mapa generado y resultados aprobados para la demostración. |

**Método previsto.** Alinear datos de relieve y Sentinel-2 a una cuadrícula común; agrupar celdas por ladera o bloque; comparar regresión logística con ElasticNet y CatBoost usando validación espacial. Si no hay suficientes bloques independientes con ambas clases, no presentar métricas de generalización.
