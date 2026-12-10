# Mapas
[geoalerta.html](geoalerta.html) es la vista de referencia, sin puntuaciones.
Ejecutar `python -m geoalerta.viewer` desde la raíz para reproducirla sin entradas.
Con predicciones y metadatos verificados, usar una salida distinta:

```bash
python -m geoalerta.viewer --strict --output results/maps/geoalerta-results.html
```

Comprobar también que las celdas coincidan con la cuadrícula y la corrida
del modelo. Un mapa renderizado no es una validación científica.
