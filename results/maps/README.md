# Mapas
[geoalerta.html](geoalerta.html) es la vista de referencia, sin puntuaciones.
Ejecutar `python -m geoalerta.visor` desde la raíz para reproducirla sin entradas.
Con predicciones y metadatos verificados, usar una salida distinta:

```bash
python -m geoalerta.visor --strict --output results/maps/geoalerta-resultados.html
```

Comprobar también que las celdas coincidan con la cuadrícula y la corrida
del modelo. Un mapa renderizado no es una validación científica.
