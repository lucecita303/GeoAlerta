# GeoAlerta IA - Machine Learning

Responsable: Gonzalo Javier Niño Amaris

## Objetivo

Implementar modelos de susceptibilidad relativa
a deslizamientos con validacion espacial.

## Predictores

- elevation
- slope
- ndvi
- ndmi
- bsi

Las coordenadas y block_id se excluyen de X.

## Modelos

- Regresion logistica ElasticNet.
- CatBoost.
- XGBoost.

## Validacion

- GroupKFold.
- Separacion de bloques espaciales.
- Verificacion de ambas clases por particion.
- Preprocesamiento dentro de cada fold.

## Metricas

- Average Precision.
- Precision.
- Recall.
- F1.
- ROC-AUC.
- Matrices de confusion.

## Resultados tecnicos verificados

- 4804 registros ambientales reales.
- 39 bloques espaciales provisionales.
- Cinco predictores ambientales.
- Cero valores faltantes en los predictores.
- Siete pruebas automatizadas iniciales exitosas.
- Quince ajustes iniciales con datos sinteticos.

## Instalacion

    pip install -r requirements-ml.txt

## Pruebas

    python -m unittest discover -s tests -v

## Limitaciones

El dataset etiquetado inicialmente solo contiene
el encabezado.

Los eventos historicos requieren verificar su
independencia espacial y pertinencia geografica.

El entrenamiento real permanece bloqueado hasta
contar con suficientes etiquetas verificables
y muestras de comparacion justificadas.

Las pruebas sinteticas no representan resultados
cientificos ni capacidad predictiva real.

GeoAlerta IA es un prototipo academico y no
constituye un sistema operativo de alertas.
