# Vista de feria: diseño y datos

[Abrir el HTML de feria](../results/maps/geoalerta-feria.html). Para usarlo fuera de GitHub, descárgalo con **Download raw file** y ábrelo en el navegador. El mapa y las gráficas funcionan sin servidor ni conexión; solo los enlaces a fuentes salen a internet. El [visor Folium original](../results/maps/geoalerta.html) sigue disponible.

## Decisiones visuales

- **El mapa cuenta la historia.** Un panel de territorio acompaña a otro de lectura: al cambiar variable se actualizan mapa, leyenda e histograma; seleccionar una barra resalta las celdas correspondientes. El recorrido reproduce el vínculo mapa–narrativa de los [sidecars de ArcGIS StoryMaps](https://storymaps.arcgis.com/stories/82509aafc8ba435f8c1264122d299763).
- **Color con un significado estable.** En **Variables**, la rampa azul muestra valores de menor a mayor, como en una [paleta secuencial ColorBrewer](https://colorbrewer2.org/learnmore/schemes.html). El borde claro identifica la vereda y la trama gris señala falta de datos. El **Semáforo demo** usa verde, amarillo y rojo solo para grupos de pendiente observada; los nombres, símbolos y filtros ayudan a diferenciar los grupos sin depender del color, en línea con la [guía WCAG sobre uso del color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
- **Movimiento con un propósito.** Una transición breve de opacidad acompaña los cambios de capa; no hay animaciones que simulen un evento. Se respeta la preferencia de [movimiento reducido](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html). Referencia: [movimiento en Material 3](https://m3.material.io/styles/motion/overview/how-it-works).
- **Skeleton, no espera fabricada.** Los marcadores reservan el espacio del mapa y el gráfico mientras se leen y dibujan los datos integrados. Se retiran al terminar la preparación; los paneles exponen su estado con `aria-busy`. Si falla la carga, aparece un mensaje en vez de quedar un esqueleto indefinido. [Patrones de carga, IBM Carbon](https://www.carbondesignsystem.com/building-blocks/core/patterns/loading).

## Procedencia y reproducción

La vista representa las 4.804 celdas del [corte ambiental documentado por Felipe](https://github.com/lucecita303/GeoAlerta/tree/78595c2dd3e7fee55f7c2794424fa8ba94a5de46/data/processed): 4.804 de 11.849 centros de celda candidatos. Los gráficos son distribuciones de las observaciones, no resultados de entrenamiento. El límite veredal es de referencia y no delimita un deslizamiento. No se usa cartografía base ni se publican ubicaciones de eventos inferidas.

Desde la raíz del repositorio, con `grid.csv` y `pilot_boundary.geojson` de ese corte:

```bash
python scripts/build_feria.py --grid data/processed/grid.csv --boundary data/processed/pilot_boundary.geojson --centros-candidatos 11849 --source-ref 78595c2dd3e7fee55f7c2794424fa8ba94a5de46
```

El generador comprueba el encabezado, los rangos, las coordenadas únicas y que cada centro esté dentro del límite. Los valores se empaquetan con precisión de visualización (0,1 m, 0,01° y 0,0001 para índices); el CSV original sigue siendo la fuente de análisis. El HTML conserva la referencia del corte y las huellas de sus entradas. Para la feria, abre con el semáforo, selecciona un grupo en el mapa y luego usa el diagrama para llevar al jurado a las capas y al plan de validación.

## Recorrido del jurado

El panel de preguntas guía la demostración sin requerir conexión:
1. **¿Dónde hay más pendiente?** Activa pendiente y resalta las celdas del intervalo superior.
2. **¿Qué mide el satélite?** Selecciona NDMI, explica la correlación con BSI y separa exploración de importancia predictiva.
3. **¿Qué delimita la línea?** Destaca el perímetro veredal y explica por qué no se dibuja el origen del movimiento.
4. **¿Qué significan los colores?** Vuelve al semáforo, con las clases de pendiente y su advertencia.
5. **¿Ya predice deslizamientos?** Activa la validación en el diagrama y diferencia el atlas actual del mapa de susceptibilidad previsto.

## Arquitectura y condiciones de salida

**Captura → Preparación y EDA → Entrenamiento y validación → Visor.** Cada etapa explica qué entrega al siguiente paso y, cuando aplica, permite abrir su evidencia en el mismo mapa. El prototipo consume una versión trazable de la cuadrícula y del perímetro; no consume puntuaciones de entrenamiento ni expone una ruta de alertas.

| Código visual | Demostración (pendiente en este corte) | Uso previsto tras validar susceptibilidad |
|---|---|---|
| ● Verde | Hasta 20,70° · 1.602 celdas | Baja; no equivale a “zona segura” |
| ◆ Amarillo | > 20,70° y hasta 27,14° · 1.601 celdas | Media; revisar con otras fuentes |
| ▲ Rojo | > 27,14° · 1.601 celdas | Alta; priorizar revisión, sin emitir alerta oficial |
| Trama gris | Sin observación válida | Sin datos; no asignar nivel |

Los cortes de pendiente son los cuantiles empíricos P33⅓ y P66⅔ (observación ordenada de rango redondeado hacia arriba), con empates en el mismo intervalo. Sirven para ilustrar la interfaz y se recalculan con otro corte. **No son umbrales de riesgo ni de susceptibilidad.** La salida predictiva requerirá eventos de origen verificado, variables de fechas comparables, evaluación por laderas separadas y criterios de clasificación justificados antes de asignar categorías. Un mapa de susceptibilidad tampoco indica cuándo habrá un evento ni sustituye a una autoridad de gestión del riesgo.
