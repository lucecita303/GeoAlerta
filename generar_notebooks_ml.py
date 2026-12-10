from pathlib import Path
from importlib.metadata import version
import nbformat as nbf

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ROOT / "notebooks"
DOCS = ROOT / "docs"

NOTEBOOKS.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)

def md(text):
    return nbf.v4.new_markdown_cell(text.strip())

def code(text):
    return nbf.v4.new_code_cell(text.strip())

def save_notebook(filename, cells):
    nb = nbf.v4.new_notebook()
    nb.cells = cells

    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python"
        }
    }

    nbf.validate(nb)
    nbf.write(nb, NOTEBOOKS / filename)

    print(f"Generado: {filename}")

# =====================================================
# CONFIGURACION COMPARTIDA
# =====================================================

setup = """
from pathlib import Path
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from IPython.display import display

ROOT = Path.cwd().resolve()

if not (ROOT / "geoalerta").exists():
    ROOT = ROOT.parent

sys.path.insert(0, str(ROOT))

from geoalerta.ml import (
    FEATURES,
    TARGET,
    GROUP,
    load_dataset,
    dataset_summary,
    build_models,
    create_spatial_folds,
    train_and_validate,
    compare_models,
    select_best_model,
    export_metrics,
    train_final_model,
    save_final_model,
    predict_grid,
    export_predictions
)

DATA = ROOT / "data" / "processed"
REVIEW = ROOT / ".venv" / "review_data"

def resolve_file(name):
    official = DATA / name
    temporary = REVIEW / name

    if official.exists():
        return official

    return temporary

print("Repositorio:", ROOT)
print("Predictores:", FEATURES)
print("Variable objetivo:", TARGET)
print("Agrupacion espacial:", GROUP)
"""

load_training = """
dataset_path = resolve_file("dataset.csv")

df = None

if dataset_path.exists():

    try:
        df = load_dataset(dataset_path)

        print("Dataset disponible")
        print(dataset_summary(df))

    except ValueError as exc:

        print("Entrenamiento bloqueado:", exc)

else:

    print("Dataset etiquetado no disponible.")
"""

# =====================================================
# NOTEBOOK 06 - MODEL TRAINING
# =====================================================

save_notebook(
    "06_model_training.ipynb",
    [

        md("""
# GeoAlerta IA - Entrenamiento de modelos

**Responsable:** Gonzalo Javier Niño Amaris

## Objetivo

Implementar modelos de Machine Learning para
estimar susceptibilidad relativa a deslizamientos
mediante variables ambientales y validacion espacial.

El proyecto no constituye un sistema operativo
de alertas ni una evaluacion oficial del riesgo.
        """),

        md("## 1. Configuracion del entorno"),

        code(setup),

        md("""
## 2. Validacion del grid ambiental

Se verifica el contrato de datos, tipos,
valores faltantes, coordenadas, rangos
y agrupacion espacial.
        """),

        code("""
grid_path = resolve_file("grid.csv")

grid = None

if grid_path.exists():

    grid = load_dataset(
        grid_path,
        training=False
    )

    print("Archivo:", grid_path)
    print(dataset_summary(grid))

    display(grid.head())
    display(grid.dtypes)
    display(grid[FEATURES].describe())

else:

    print("Grid ambiental no disponible.")
        """),

        md("## 3. Distribucion espacial"),

        code("""
if grid is not None:

    block_counts = (
        grid.groupby(GROUP)
        .size()
        .sort_values(ascending=False)
    )

    display(
        block_counts.rename("registros")
    )

    plt.figure(figsize=(12, 5))

    block_counts.plot(
        kind="bar",
        color="steelblue"
    )

    plt.title(
        "Distribucion de registros por bloque"
    )

    plt.xlabel("Bloque espacial")
    plt.ylabel("Numero de registros")

    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()

else:

    print("No hay grid disponible.")
        """),

        md("""
## 4. Variables predictoras

Se conservan inicialmente las cinco variables
ambientales recomendadas por el analisis
exploratorio del proyecto.

| Variable | Descripcion |
|---|---|
| elevation | Elevacion del terreno |
| slope | Pendiente |
| ndvi | Cobertura vegetal |
| ndmi | Humedad de la vegetacion |
| bsi | Suelo expuesto |

Las coordenadas y block_id se excluyen
de las variables predictoras.

El preprocesamiento se ajusta dentro de
cada particion de entrenamiento para evitar
fugas de informacion.
        """),

        code("""
print("Variables seleccionadas:")

for feature in FEATURES:
    print("-", feature)

assert "latitude" not in FEATURES
assert "longitude" not in FEATURES
assert GROUP not in FEATURES
assert TARGET not in FEATURES

print("Seleccion de predictores correcta.")
        """),

        md("""
## 5. Modelos candidatos

### ElasticNet

Regresion logistica con regularizacion
combinada L1 y L2.

### CatBoost

Modelo de gradient boosting basado en
arboles de decision.

### XGBoost

Modelo de gradient boosting utilizado
como alternativa de comparacion.
        """),

        code("""
models = build_models()

for name, model in models.items():

    print("=" * 60)
    print(name)
    print(model)
        """),

        md("""
## 6. Validacion del dataset etiquetado

El entrenamiento requiere eventos verificables,
muestras de comparacion justificadas y
grupos espaciales independientes.
        """),

        code(load_training),

        md("## 7. Preparacion del entrenamiento"),

        code("""
DATASET_APPROVED = False

if df is not None:

    X = df[FEATURES]
    y = df[TARGET]
    groups = df[GROUP]

    print("Dimensiones de X:", X.shape)

    display(
        y.value_counts().rename("registros")
    )

    display(
        pd.crosstab(groups, y)
    )

    if DATASET_APPROVED:

        print(
            "Dataset autorizado. "
            "Continuar en notebook 07."
        )

    else:

        print(
            "Dataset pendiente de aprobacion "
            "metodologica."
        )

else:

    print("Dataset etiquetado no disponible.")

print(
    "No se generan predicciones "
    "desde este notebook."
)
        """),

        md("""
## 8. Conclusiones

El modulo de Machine Learning implementa
los tres modelos candidatos y la validacion
del contrato de datos.

La disponibilidad de datos ambientales
no garantiza la existencia de etiquetas
adecuadas para entrenamiento.

Sin suficientes eventos independientes y
muestras de comparacion justificadas no
se pueden reportar metricas predictivas
reales.

Las pruebas sinteticas verifican el
funcionamiento del software, no su
rendimiento cientifico.
        """)

    ]
)

# =====================================================
# NOTEBOOK 07 - SPATIAL VALIDATION
# =====================================================

save_notebook(
    "07_spatial_validation.ipynb",
    [

        md("""
# GeoAlerta IA - Validacion espacial

**Responsable:** Gonzalo Javier Niño Amaris

## Objetivo

Evaluar la generalizacion espacial de
ElasticNet, CatBoost y XGBoost mediante
GroupKFold.

Los bloques de entrenamiento y evaluacion
no deben compartir registros ni eventos
dependientes.
        """),

        md("## 1. Configuracion del entorno"),

        code(setup),

        md("## 2. Lectura del dataset"),

        code(load_training),

        md("""
## 3. Metodologia de validacion espacial

Se utiliza GroupKFold con un maximo
de cinco particiones.

Cada particion debe cumplir:

- Separacion de bloques espaciales.
- Presencia de ambas clases en entrenamiento.
- Presencia de ambas clases en evaluacion.
- Ausencia de fugas de informacion.
- Agrupacion de eventos completos.

La separacion por block_id no sustituye
la revision de independencia de eventos
y laderas.
        """),

        code("""
folds = []

if df is not None:

    folds = create_spatial_folds(
        df,
        n_splits=5
    )

    audit = pd.DataFrame([
        {
            "fold": f["fold"],
            "train_samples": f["train_samples"],
            "test_samples": f["test_samples"],
            "valid": f["valid"]
        }
        for f in folds
    ])

    display(audit)

    for f in folds:

        train = df.iloc[f["train_idx"]]
        test = df.iloc[f["test_idx"]]

        train_groups = set(train[GROUP])
        test_groups = set(test[GROUP])

        assert train_groups.isdisjoint(
            test_groups
        )

        print("=" * 50)
        print("Fold:", f["fold"])

        print(
            "Clases entrenamiento:",
            train[TARGET].value_counts().to_dict()
        )

        print(
            "Clases evaluacion:",
            test[TARGET].value_counts().to_dict()
        )

        print(
            "Bloques entrenamiento:",
            len(train_groups)
        )

        print(
            "Bloques evaluacion:",
            len(test_groups)
        )

else:

    print(
        "No existen datos etiquetados "
        "para construir particiones."
    )
        """),

        md("""
## 4. Metricas de evaluacion

| Metrica | Proposito |
|---|---|
| Average Precision | Rendimiento precision-recall |
| Precision | Proporcion de positivos predichos correctos |
| Recall | Capacidad de detectar positivos |
| F1 | Equilibrio entre precision y recall |
| ROC-AUC | Capacidad de discriminacion |

Average Precision es el criterio principal
de comparacion entre modelos.

Se utiliza un umbral fijo de 0.5 para
las metricas de clasificacion.
        """),

        code("""
DATASET_APPROVED = False

metrics = None
diagnostics = None
comparison = None
oof = None

if (
    df is not None
    and DATASET_APPROVED
    and len(folds) >= 2
    and all(f["valid"] for f in folds)
):

    metrics, diagnostics, oof = (
        train_and_validate(
            df,
            n_splits=5
        )
    )

    comparison = compare_models(metrics)

    print("Metricas por fold:")
    display(metrics)

    print("Diagnostico:")
    display(diagnostics)

    print("Comparacion de modelos:")
    display(comparison)

    export_metrics(
        metrics,
        diagnostics,
        comparison
    )

else:

    print("Evaluacion real bloqueada.")
    print("No se exportaron metricas.")
        """),

        md("## 5. Comparacion visual de modelos"),

        code("""
if metrics is not None and not metrics.empty:

    valid_metrics = metrics.dropna(
        subset=["average_precision"]
    )

    if not valid_metrics.empty:

        averages = (
            valid_metrics
            .groupby("model")["average_precision"]
            .mean()
            .sort_values(ascending=False)
        )

        plt.figure(figsize=(8, 5))

        averages.plot(
            kind="bar",
            color="steelblue"
        )

        plt.title(
            "Average Precision por modelo"
        )

        plt.ylabel("Average Precision")
        plt.ylim(0, 1)
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.show()

    else:

        print("No hay metricas validas.")

else:

    print(
        "No existen resultados predictivos "
        "para comparar."
    )
        """),

        md("## 6. Matrices de confusion"),

        code("""
from sklearn.metrics import confusion_matrix

if oof is not None and not oof.empty:

    for name, part in oof.groupby("model"):

        y_true = part[TARGET]

        y_pred = (
            part["susceptibility_score"] >= 0.5
        ).astype(int)

        matrix = confusion_matrix(
            y_true,
            y_pred,
            labels=[0, 1]
        )

        print("Modelo:", name)

        display(
            pd.DataFrame(
                matrix,
                index=["Real 0", "Real 1"],
                columns=[
                    "Predicho 0",
                    "Predicho 1"
                ]
            )
        )

else:

    print(
        "No hay predicciones de validacion."
    )
        """),

        md("""
## 7. Seleccion del modelo final

El modelo seleccionado debe tener
particiones espaciales validas y
resultados completos.

La seleccion utiliza Average Precision
como criterio principal.
        """),

        code("""
best = None

if comparison is not None:

    try:

        best = select_best_model(comparison)

        print(
            "Modelo seleccionado:",
            best
        )

    except ValueError as exc:

        print(
            "Seleccion bloqueada:",
            exc
        )

else:

    print(
        "No existe una comparacion "
        "predictiva valida."
    )
        """),

        md("""
## 8. Entrenamiento final y exportacion

La exportacion requiere aprobacion
explicita de la validacion cientifica.

El susceptibility_score representa
susceptibilidad relativa entre 0 y 1.

No representa una probabilidad temporal
calibrada ni una alerta operativa.
        """),

        code("""
SPATIAL_VALIDATION_APPROVED = False

if (
    best is not None
    and df is not None
    and DATASET_APPROVED
    and SPATIAL_VALIDATION_APPROVED
):

    model = train_final_model(
        df,
        best,
        spatial_validation_approved=True
    )

    grid = load_dataset(
        resolve_file("grid.csv"),
        training=False
    )

    predictions = predict_grid(
        model,
        grid
    )

    save_final_model(
        model,
        best
    )

    export_predictions(
        predictions,
        spatial_validation_approved=True
    )

    display(predictions.head())

    print(
        "Predicciones exportadas correctamente."
    )

else:

    print(
        "Exportacion predictiva no autorizada."
    )

    print(
        "No se generaron modelos finales "
        "ni predicciones reales."
    )
        """),

        md("""
## 9. Conclusiones y limitaciones

El pipeline de validacion espacial
esta implementado y preparado para
recibir datos etiquetados verificables.

Las pruebas sinteticas demuestran
funcionamiento tecnico, no capacidad
predictiva sobre Monteadentro.

Mientras no existan suficientes eventos
independientes y muestras de comparacion,
la entrega corresponde a un prototipo
metodologico funcional.

No se presentan metricas inventadas
ni mapas predictivos sin respaldo.
        """)

    ]
)

# =====================================================
# GENERAR DEPENDENCIAS
# =====================================================

packages = [
    "numpy",
    "pandas",
    "scikit-learn",
    "catboost",
    "xgboost",
    "matplotlib",
    "seaborn",
    "joblib",
    "jupyter",
    "ipykernel",
    "nbformat"
]

requirements = []

for package in packages:

    requirements.append(
        f"{package}=={version(package)}"
    )

requirements_path = ROOT / "requirements-ml.txt"

requirements_path.write_text(
    "\n".join(requirements) + "\n",
    encoding="utf-8"
)

print("Generado: requirements-ml.txt")

# =====================================================
# GENERAR DOCUMENTACION TECNICA
# =====================================================

documentation = """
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
"""

documentation_path = DOCS / "machine_learning.md"

documentation_path.write_text(
    documentation.strip() + "\n",
    encoding="utf-8"
)

print("Generado: docs/machine_learning.md")

print()
print("=" * 60)
print("GENERACION COMPLETADA CORRECTAMENTE")
print("=" * 60)

print("Archivos generados:")
print("1. notebooks/06_model_training.ipynb")
print("2. notebooks/07_spatial_validation.ipynb")
print("3. requirements-ml.txt")
print("4. docs/machine_learning.md")
