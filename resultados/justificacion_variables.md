# GeoAlerta IA — Justificación de variables

**Responsable:** Viviana Marcela Jimenez Rojas

## Variables candidatas

| Variable | Justificación |
|---|---|
| Elevación | Permite caracterizar la altitud y las condiciones topográficas del terreno. |
| Pendiente | Representa la inclinación del terreno, característica relevante para estudiar su estabilidad. |
| NDVI | Permite caracterizar la cobertura vegetal. |
| NDMI | Proporciona información relacionada con la humedad de la vegetación. |
| BSI | Permite identificar características relacionadas con el suelo expuesto. |

## Resultados del análisis exploratorio

Se analizaron 4.804 registros ambientales distribuidos en 39 bloques geográficos provisionales, sin valores faltantes.

Se identificaron correlaciones fuertes entre NDVI, NDMI y BSI, especialmente entre NDMI y BSI, con un coeficiente de -0,988.

## Resultados del PCA

Los primeros dos componentes principales conservan el 80,08 % de la variabilidad de los datos. Al utilizar tres componentes, este porcentaje aumenta al 95,96 %.

## Recomendación

Conservar inicialmente las cinco variables ambientales como predictores candidatos y evaluar posteriormente la conveniencia de reducir variables o utilizar PCA mediante validación espacial de los modelos.

Las coordenadas geográficas y el identificador de bloque no se consideran predictores.

## Limitaciones

Actualmente no existen muestras etiquetadas de deslizamientos que permitan realizar comparaciones entre clases o determinar la importancia predictiva de las variables.

Los resultados obtenidos corresponden a un análisis exploratorio ambiental y no constituyen una predicción de susceptibilidad ni una evaluación oficial de riesgo.