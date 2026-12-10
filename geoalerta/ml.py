
from pathlib import Path

import numpy as np
import pandas as pd

# Rutas del proyecto
ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"
METRICS_DIR = ROOT / "results" / "metrics"
FIGURES_DIR = ROOT / "results" / "figures"

DATASET_PATH = DATA_DIR / "dataset.csv"
GRID_PATH = DATA_DIR / "grid.csv"

# Variables predictoras
FEATURES = [
    "elevation",
    "slope",
    "ndvi",
    "ndmi",
    "bsi",
]

TARGET = "landslide"
GROUP = "block_id"

COORDINATES = ["latitude", "longitude"]

GRID_COLUMNS = COORDINATES + [GROUP] + FEATURES
DATASET_COLUMNS = GRID_COLUMNS + [TARGET]

RANDOM_STATE = 42

def load_dataset(path=DATASET_PATH, training=True):
    """Carga y valida los datos según el contrato GeoAlerta."""

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"Archivo no disponible: {path}"
        )

    df = pd.read_csv(
        path,
        encoding="utf-8",
        dtype={GROUP: "string"},
        keep_default_na=False,
        na_values=[""],
    )

    expected = DATASET_COLUMNS if training else GRID_COLUMNS

    if list(df.columns) != expected:
        raise ValueError(
            f"Encabezado incorrecto. Se esperaba: {expected}"
        )

    if df.empty:
        raise ValueError("El archivo no contiene registros.")

    numeric_columns = COORDINATES + FEATURES

    if training:
        numeric_columns += [TARGET]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="raise"
        )

        if np.isinf(df[column]).any():
            raise ValueError(
                f"Valores infinitos en {column}"
            )

    required = COORDINATES + [GROUP]

    if training:
        required += [TARGET]

    if df[required].isna().any().any():
        raise ValueError(
            "Existen campos obligatorios vacios."
        )

    df[GROUP] = df[GROUP].str.strip()

    if df[GROUP].eq("").any():
        raise ValueError("Existen bloques vacios.")

    if df.duplicated(subset=COORDINATES).any():
        raise ValueError("Existen coordenadas duplicadas.")

    ranges = {
        "latitude": (-90, 90),
        "longitude": (-180, 180),
        "slope": (0, 90),
        "ndvi": (-1, 1),
        "ndmi": (-1, 1),
        "bsi": (-1, 1),
    }

    for column, (minimum, maximum) in ranges.items():
        values = df[column].dropna()

        if not values.between(minimum, maximum).all():
            raise ValueError(
                f"Valores fuera de rango en {column}"
            )

    if training:
        if not df[TARGET].isin([0, 1]).all():
            raise ValueError("Etiquetas invalidas.")

        df[TARGET] = df[TARGET].astype(int)

        if df[TARGET].nunique() != 2:
            raise ValueError(
                "El dataset debe contener ambas clases."
            )

        if df[GROUP].nunique() < 2:
            raise ValueError(
                "No hay suficientes bloques espaciales."
            )

    return df

def dataset_summary(df):
    """Genera un resumen de calidad del dataset."""

    summary = {
        "total_records": len(df),
        "total_blocks": df[GROUP].nunique(),
        "missing_values": df[FEATURES].isna().sum().to_dict(),
    }

    if TARGET in df.columns:
        summary["class_distribution"] = (
            df[TARGET].value_counts().to_dict()
        )

        summary["blocks_by_class"] = (
            df.groupby(TARGET)[GROUP].nunique().to_dict()
        )

    return summary


from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import (
    average_precision_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

from catboost import CatBoostClassifier
from xgboost import XGBClassifier

from sklearn.base import clone

def build_models():
    """Construye los modelos candidatos de GeoAlerta."""

    models = {
        "ElasticNet": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                ("classifier", LogisticRegression(
                    solver="saga",
                    l1_ratio=0.5,
                    C=1.0,
                    max_iter=5000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                )),
                solver="saga",
                l1_ratio=0.5,
                C=1.0,
                max_iter=5000,
                class_weight="balanced",
                random_state=RANDOM_STATE,
            )),
        ]),

        "CatBoost": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("classifier", CatBoostClassifier(
                iterations=300,
                depth=5,
                learning_rate=0.05,
                loss_function="Logloss",
                auto_class_weights="Balanced",
                random_seed=RANDOM_STATE,
                verbose=False,
                allow_writing_files=False,
                thread_count=2,
            )),
        ]),

        "XGBoost": Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("classifier", XGBClassifier(
                n_estimators=300,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="binary:logistic",
                eval_metric="logloss",
                tree_method="hist",
                random_state=RANDOM_STATE,
                n_jobs=2,
            )),
        ]),
    }

    return models



def create_spatial_folds(df, n_splits=5):
    """Crea particiones espaciales sin compartir bloques."""

    total_groups = df[GROUP].nunique()
    n_splits = min(n_splits, total_groups)

    if n_splits < 2:
        raise ValueError(
            "Se necesitan al menos dos bloques espaciales."
        )

    splitter = GroupKFold(n_splits=n_splits)

    X = df[FEATURES]
    y = df[TARGET]
    groups = df[GROUP]

    folds = []

    for fold, (train_idx, test_idx) in enumerate(
        splitter.split(X, y, groups),
        start=1,
    ):
        train_groups = set(groups.iloc[train_idx])
        test_groups = set(groups.iloc[test_idx])

        if train_groups.intersection(test_groups):
            raise ValueError(
                f"Fuga espacial detectada en fold {fold}"
            )

        train_classes = y.iloc[train_idx].nunique()
        test_classes = y.iloc[test_idx].nunique()

        valid = train_classes == 2 and test_classes == 2

        folds.append({
            "fold": fold,
            "train_idx": train_idx,
            "test_idx": test_idx,
            "train_blocks": len(train_groups),
            "test_blocks": len(test_groups),
            "train_samples": len(train_idx),
            "test_samples": len(test_idx),
            "valid": valid,
        })

    return folds



def evaluate_predictions(y_true, y_score, threshold=0.5):
    """Calcula las metricas de clasificacion binaria."""

    if len(np.unique(y_true)) != 2:
        raise ValueError(
            "La evaluacion requiere ambas clases."
        )

    y_pred = (np.asarray(y_score) >= threshold).astype(int)

    return {
        "average_precision": average_precision_score(
            y_true, y_score
        ),
        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "f1": f1_score(
            y_true, y_pred, zero_division=0
        ),
        "roc_auc": roc_auc_score(
            y_true, y_score
        ),
    }






def train_and_validate(df, n_splits=5):
    """Entrena y evalua los modelos mediante bloques espaciales."""

    models = build_models()
    folds = create_spatial_folds(df, n_splits)

    X = df[FEATURES]
    y = df[TARGET]

    results = []
    diagnostics = []
    predictions = []

    metric_names = [
        "average_precision",
        "precision",
        "recall",
        "f1",
        "roc_auc",
    ]

    for model_name, model in models.items():

        print(f"\nEvaluando modelo: {model_name}")

        for partition in folds:

            fold = partition["fold"]

            row = {
                "model": model_name,
                "fold": fold,
                **{metric: np.nan for metric in metric_names},
            }

            diagnostic = {
                "model": model_name,
                "fold": fold,
                "train_blocks": partition["train_blocks"],
                "test_blocks": partition["test_blocks"],
                "train_samples": partition["train_samples"],
                "test_samples": partition["test_samples"],
                "status": "pending",
                "reason": "",
            }

            if not partition["valid"]:

                diagnostic["status"] = "skipped"
                diagnostic["reason"] = (
                    "Una particion no contiene ambas clases."
                )

                results.append(row)
                diagnostics.append(diagnostic)

                print(f"Fold {fold}: omitido")
                continue

            train_idx = partition["train_idx"]
            test_idx = partition["test_idx"]

            X_train = X.iloc[train_idx]
            X_test = X.iloc[test_idx]

            y_train = y.iloc[train_idx]
            y_test = y.iloc[test_idx]

            try:
                if X_train.isna().all().any():
                    raise ValueError(
                        "Una variable no tiene datos en entrenamiento."
                    )

                estimator = clone(model)

                estimator.fit(X_train, y_train)

                y_score = estimator.predict_proba(X_test)[:, 1]

                if not np.isfinite(y_score).all():
                    raise ValueError("Predicciones no finitas.")

                metrics = evaluate_predictions(y_test, y_score)

                row.update(metrics)

                fold_predictions = df.iloc[test_idx][
                    COORDINATES + [GROUP, TARGET]
                ].copy()

                fold_predictions["model"] = model_name
                fold_predictions["fold"] = fold
                fold_predictions["susceptibility_score"] = y_score

                predictions.append(fold_predictions)

                diagnostic["status"] = "ok"

                print(
                    f"Fold {fold}: "
                    f"AP={metrics['average_precision']:.4f} | "
                    f"F1={metrics['f1']:.4f} | "
                    f"ROC-AUC={metrics['roc_auc']:.4f}"
                )

            except Exception as error:

                diagnostic["status"] = "error"
                diagnostic["reason"] = str(error)

                print(f"Fold {fold}: error - {error}")

            results.append(row)
            diagnostics.append(diagnostic)

    metrics_df = pd.DataFrame(results)
    diagnostics_df = pd.DataFrame(diagnostics)

    predictions_df = (
        pd.concat(predictions, ignore_index=True)
        if predictions
        else pd.DataFrame()
    )

    return metrics_df, diagnostics_df, predictions_df



def compare_models(metrics_df):
    """Resume el rendimiento y la variabilidad de cada modelo."""

    metrics = [
        "average_precision",
        "precision",
        "recall",
        "f1",
        "roc_auc",
    ]

    grouped = metrics_df.groupby("model")

    summary = grouped[metrics].agg(["mean", "std"])

    summary.columns = [
        f"{metric}_{statistic}"
        for metric, statistic in summary.columns
    ]

    summary["total_folds"] = grouped.size()

    summary["valid_folds"] = (
        grouped["average_precision"].count()
    )

    summary["eligible"] = (
        (summary["valid_folds"] >= 2)
        & (summary["valid_folds"] == summary["total_folds"])
    )

    summary = summary.sort_values(
        by=["eligible", "average_precision_mean"],
        ascending=[False, False],
        na_position="last",
    )

    return summary.reset_index()


def select_best_model(summary):
    """Selecciona un candidato con validacion completa."""

    candidates = summary[summary["eligible"]]

    if candidates.empty:
        raise ValueError(
            "No hay modelos con validacion espacial completa."
        )

    return candidates.iloc[0]["model"]



def export_metrics(metrics_df, diagnostics_df, summary_df):
    """Exporta los resultados de la validacion espacial."""

    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    metric_columns = [
        "model",
        "fold",
        "average_precision",
        "precision",
        "recall",
        "f1",
        "roc_auc",
    ]

    metrics_df[metric_columns].to_csv(
        METRICS_DIR / "metrics.csv",
        index=False,
        na_rep="",
    )

    diagnostics_df.to_csv(
        METRICS_DIR / "validation_diagnostics.csv",
        index=False,
    )

    summary_df.to_csv(
        METRICS_DIR / "model_comparison.csv",
        index=False,
        na_rep="",
    )

    print(f"Metricas exportadas en: {METRICS_DIR}")




import joblib


def train_final_model(df, model_name, *, spatial_validation_approved=False):
    """Entrena el modelo seleccionado con todos los datos reales."""

    if not spatial_validation_approved:
        raise ValueError(
            "Se requiere aprobar la validacion espacial."
        )

    models = build_models()

    if model_name not in models:
        raise ValueError(
            f"Modelo desconocido: {model_name}"
        )

    X = df[FEATURES]
    y = df[TARGET]

    if X.isna().all().any():
        raise ValueError(
            "Existen variables completamente vacias."
        )

    if y.nunique() != 2:
        raise ValueError(
            "El entrenamiento requiere ambas clases."
        )

    model = clone(models[model_name])

    model.fit(X, y)

    print(f"Modelo final entrenado: {model_name}")
    print(f"Registros utilizados: {len(df)}")

    return model


def save_final_model(model, model_name):

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    path = MODELS_DIR / "final_model.joblib"

    artifact = {
        "model": model,
        "model_name": model_name,
        "features": FEATURES.copy(),
        "random_state": RANDOM_STATE,
    }

    joblib.dump(artifact, path)

    print(f"Modelo guardado en: {path}")

    return path

PREDICTIONS_PATH = DATA_DIR / "predictions.csv"

PREDICTION_COLUMNS = [
    "latitude",
    "longitude",
    "block_id",
    "susceptibility_score",
]

def predict_grid(model, grid):

    """Calcula la susceptibilidad relativa de cada celda."""

    if list(grid.columns) != GRID_COLUMNS:
        raise ValueError(
            "El grid no cumple el contrato de datos."
        )

    if grid.empty:
        raise ValueError("El grid esta vacio.")

    if grid[FEATURES].isna().all(axis=1).any():
        raise ValueError(
            "Existen celdas sin ninguna variable ambiental."
        )

    scores = model.predict_proba(
        grid[FEATURES]
    )[:, 1]

    if not np.isfinite(scores).all():
        raise ValueError(
            "Se encontraron predicciones no finitas."
        )

    if not ((scores >= 0) & (scores <= 1)).all():
        raise ValueError(
            "Predicciones fuera del rango permitido."
        )

    predictions = grid[
        COORDINATES + [GROUP]
    ].copy()

    predictions["susceptibility_score"] = scores

    return predictions[PREDICTION_COLUMNS]

def export_predictions(
    predictions,
    path=PREDICTIONS_PATH,
    *,
    spatial_validation_approved=False,
):

    if not spatial_validation_approved:
        raise ValueError(
            "No se permite publicar predicciones sin "
            "aprobar la validacion espacial."
        )

    if list(predictions.columns) != PREDICTION_COLUMNS:
        raise ValueError(
            "Encabezado de predicciones incorrecto."
        )

    if predictions.empty:
        raise ValueError("No hay predicciones.")

    if predictions.isna().any().any():
        raise ValueError("Existen valores faltantes.")

    if predictions.duplicated(COORDINATES).any():
        raise ValueError("Coordenadas duplicadas.")

    if not predictions["susceptibility_score"].between(
        0, 1
    ).all():
        raise ValueError("Susceptibilidad fuera de rango.")

    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    predictions.to_csv(
        path,
        index=False,
        float_format="%.10f",
    )

    print(f"Predicciones exportadas: {path}")
    print(f"Total de celdas: {len(predictions)}")

    return path


   




