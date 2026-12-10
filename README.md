# GeoAlerta IA

Piloto académico de la Feria de Inteligencia Artificial 2026. Estudia la **susceptibilidad a deslizamientos** en la vereda Monteadentro, Pamplona (Norte de Santander), a partir de datos geoespaciales. La vista de feria reúne mapa, gráficas y arquitectura interactiva en un HTML sin conexión. El visor Folium queda como mapa de referencia.

El [informe de gestión de la Alcaldía de Pamplona](https://pamplona-nortedesantander.gov.co/Transparencia/InformesdeGestion/1.%20INFORME%20T%C3%89CNICO%20FINANCIERO%20AVANCE%20PDM%20-%20I%20SEM.2026%20PAMPLONA.pdf#page=83) documenta el seguimiento de un proceso de remoción en masa en Monteadentro. El informe da contexto al piloto; no se usa para inventar coordenadas, fechas de inicio o etiquetas por celda.

## Estado de la entrega

La [guía de la presentación](docs/alcance-demostracion.md) reúne el alcance, las funcionalidades previstas, las coordenadas del perímetro de referencia y los enlaces a los insumos del equipo. La cuadrícula ambiental y el análisis exploratorio están disponibles. Aún faltan etiquetas verificadas para entrenar y evaluar el modelo del piloto. El mapa base no muestra una zona clasificada.

El puntaje del modelo, si se publica, expresa susceptibilidad relativa en una escala de 0 a 1. No indica cuándo ocurrirá un deslizamiento ni permite decidir si un camino es seguro. Esta demostración no emite alertas ni reemplaza a las autoridades de gestión del riesgo.

## Vista interactiva para la feria

Descarga [el atlas de Monteadentro](results/maps/geoalerta-feria.html) con **Download raw file** y abre el HTML en tu navegador. Incluye semáforo didáctico de pendiente, cinco variables ambientales, gráfica enlazada, preguntas del jurado y un diagrama que abre la evidencia de cada etapa. El semáforo no muestra riesgo ni predicciones. Véanse la [procedencia y decisiones de diseño](docs/diseno-interfaz.md).

## Entrega de datos de Monteadentro

La [entrega de Felipe](data/processed/metadata.md) incluye 4.804 celdas válidas y 39 bloques provisionales. El [dataset preliminar de Pamplona](data/processed/dataset.csv) incluye cinco celdas positivas aproximadas de reportes SIMMA y cinco celdas de comparación en Monteadentro. Sirve para pruebas exploratorias del pipeline. Para validar el piloto, aún se requiere confirmar el origen de los eventos y la independencia de los bloques.

Ejecutar los cuadernos 01, 02 y 03 en orden con el entorno geoalerta-datos descrito en 01. Los originales se descargan en data/raw/monteadentro/. El cuaderno 02 audita los archivos y genera la entrega contractual; el 03 guarda mapas RGB, máscara SCL y cobertura por sector. El [comparativo preliminar](notebooks/preliminary/model_comparison_with_timing.ipynb) utiliza su propio environment.yml y datos sintéticos para probar los modelos.

## Generar el visor Folium

Desde la raíz del repositorio, con Python instalado:

```bash
python -m pip install -r requirements.txt
python -m geoalerta.viewer
```

Abre `results/maps/geoalerta.html` en el navegador. También puedes descargar el [HTML de referencia generado](results/maps/geoalerta.html) desde GitHub con **Download raw file**. Sin CSV de predicciones, el visor muestra una vista municipal de referencia, con el límite del piloto solo si hay un GeoJSON validado. Las teselas y los recursos que carga el mapa pueden requerir conexión a internet. Consulta `python -m geoalerta.viewer --help` para las opciones de ejecución.

La ruta de intercambio acordada es `data/processed/`. Para generar una salida separada con predicciones verificadas:

```bash
python -m geoalerta.viewer --strict --predictions data/processed/predictions.csv --metadata data/processed/metadata.md --boundary data/processed/pilot_boundary.geojson --output results/maps/geoalerta-results.html
```

Incluye `--boundary` solo si tienes un GeoJSON validado. Cuando existe `predictions.csv`, se exige `metadata.md` no vacío y en UTF-8. El programa verifica estructura y presencia; el equipo verifica procedencia, calidad y autorización de publicación.

Para correr las pruebas del visor:

```bash
python -m unittest discover -s tests -v
```

No copies archivos de fuentes restringidas al repositorio público. Conserva la licencia, el enlace y la fecha de consulta de cada insumo.

## Rutas compartidas

| Ruta | Uso |
| --- | --- |
| [data/raw/](data/raw/) | Fuentes originales locales; no se suben al repositorio por defecto. |
| [data/processed/](data/processed/) | Dataset, cuadrícula, metadatos y predicciones según el contrato. |
| [notebooks/](notebooks/) | Secuencia 01–08 para integración. El 08 ejecuta el visor; el [EDA ambiental](notebooks/EDA.ipynb) está disponible por separado. |
| [models/](models/) | Modelo final e información de la corrida, cuando estén validados. |
| [results/figures/](results/figures/) | Gráficas exploratorias y de evaluación. |
| [results/metrics/](results/metrics/) | Evaluación espacial por modelo y fold. |
| [results/maps/](results/maps/) | HTML de referencia y mapas verificados. |
| [docs/SRS.md](docs/SRS.md) · [methodology](docs/methodology.md) · [references](docs/references.md) · [work plan](docs/work_plan.md) | Requisitos, método, fuentes y coordinación. |
| [Contrato de datos](docs/data-contract.md) · [Wiki](docs/wiki/Home.md) | Acuerdos del equipo y guía rápida. |
| [geoalerta/](geoalerta/) · [tests/](tests/) | Código reutilizable del visor y sus pruebas. |

Para abrir los cuadernos, usa Jupyter o VS Code con un kernel de Python que
tenga instaladas las dependencias del proyecto. No es necesario instalar
Jupyter para generar el HTML desde la terminal.

**Método previsto.** Alinear datos de relieve y Sentinel-2 a una cuadrícula común; agrupar celdas por ladera o bloque; comparar regresión logística con ElasticNet, XGBoost y CatBoost usando validación espacial. Si no hay suficientes bloques independientes con ambas clases, no presentar métricas de generalización.
