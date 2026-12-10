from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import confusion_matrix

from geoalerta.ml import (
    FEATURES,
    TARGET,
    GROUP,
    load_dataset,
    build_models,
    evaluate_predictions,
    compare_models
)

ROOT = Path(__file__).resolve().parent

OUTPUT = ROOT / "results" / "metrics" / "exploratory"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = load_dataset()

X = df[FEATURES]
y = df[TARGET]
groups = df[GROUP]

cv = StratifiedGroupKFold(
    n_splits=3,
    shuffle=True,
    random_state=42
)

folds = list(cv.split(X, y, groups))

metrics = []
diagnostics = []
predictions = []
matrices = []

print("=" * 60)
print("GEOALERTA IA - EVALUACION EXPLORATORIA")
print("=" * 60)

print("Registros:", len(df))
print("Bloques:", groups.nunique())
print("Clases:", y.value_counts().to_dict())

# Auditar las particiones antes del entrenamiento.

for fold, (train_idx, test_idx) in enumerate(folds, 1):

    train_groups = set(groups.iloc[train_idx])
    test_groups = set(groups.iloc[test_idx])

    assert train_groups.isdisjoint(test_groups)

    assert y.iloc[train_idx].nunique() == 2
    assert y.iloc[test_idx].nunique() == 2

    diagnostics.append({
        "fold": fold,
        "train_samples": len(train_idx),
        "test_samples": len(test_idx),
        "train_class_0": int(
            (y.iloc[train_idx] == 0).sum()
        ),
        "train_class_1": int(
            (y.iloc[train_idx] == 1).sum()
        ),
        "test_class_0": int(
            (y.iloc[test_idx] == 0).sum()
        ),
        "test_class_1": int(
            (y.iloc[test_idx] == 1).sum()
        ),
        "shared_blocks": 0,
        "train_blocks": ";".join(sorted(train_groups)),
        "test_blocks": ";".join(sorted(test_groups))
    })

# Entrenamiento exploratorio.

for name, estimator in build_models().items():

    print("\nEvaluando:", name)

    for fold, (train_idx, test_idx) in enumerate(folds, 1):

        model = clone(estimator)

        model.fit(
            X.iloc[train_idx],
            y.iloc[train_idx]
        )

        scores = model.predict_proba(
            X.iloc[test_idx]
        )[:, 1]

        assert np.isfinite(scores).all()

        result = evaluate_predictions(
            y.iloc[test_idx],
            scores
        )

        metrics.append({
            "model": name,
            "fold": fold,
            **result
        })

        part = df.iloc[test_idx][
            ["latitude", "longitude", GROUP, TARGET]
        ].copy()

        part["model"] = name
        part["fold"] = fold
        part["susceptibility_score"] = scores

        predictions.append(part)

        print(
            f"Fold {fold}: "
            f"AP={result['average_precision']:.4f} | "
            f"F1={result['f1']:.4f} | "
            f"ROC-AUC={result['roc_auc']:.4f}"
        )

metrics_df = pd.DataFrame(metrics)
diagnostics_df = pd.DataFrame(diagnostics)

oof = pd.concat(
    predictions,
    ignore_index=True
)

comparison = compare_models(metrics_df)

# Matrices de confusion acumuladas.

for name, part in oof.groupby("model"):

    predicted = (
        part["susceptibility_score"] >= 0.5
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        part[TARGET],
        predicted,
        labels=[0, 1]
    ).ravel()

    matrices.append({
        "model": name,
        "true_negative": tn,
        "false_positive": fp,
        "false_negative": fn,
        "true_positive": tp
    })

matrices_df = pd.DataFrame(matrices)

# Exportar exclusivamente resultados exploratorios.

metrics_df.to_csv(
    OUTPUT / "metrics.csv",
    index=False
)

diagnostics_df.to_csv(
    OUTPUT / "fold_diagnostics.csv",
    index=False
)

comparison.to_csv(
    OUTPUT / "model_comparison.csv",
    index=False
)

oof.to_csv(
    OUTPUT / "oof_predictions.csv",
    index=False
)

matrices_df.to_csv(
    OUTPUT / "confusion_matrices.csv",
    index=False
)

# Documentar restricciones.

(OUTPUT / "README.md").write_text(
    "# Evaluacion exploratoria\n\n"
    "Resultados preliminares de hackaton.\n\n"
    "- 10 muestras etiquetadas aproximadas.\n"
    "- 5 positivas y 5 de comparacion.\n"
    "- 8 grupos espaciales provisionales.\n"
    "- StratifiedGroupKFold de 3 particiones.\n"
    "- Positivos de Pamplona y controles de Monteadentro.\n"
    "- Diferencias temporales entre las imagenes.\n"
    "- Las muestras de comparacion no prueban estabilidad.\n"
    "- Eligible solo indica folds completos, no validez cientifica.\n\n"
    "No constituye una validacion predictiva definitiva.\n"
    "No se autoriza un mapa predictivo oficial.\n",
    encoding="utf-8"
)

print("\nMETRICAS POR FOLD")
print(metrics_df.to_string(index=False))

print("\nCOMPARACION DE MODELOS")
print(comparison.to_string(index=False))

print("\nMATRICES DE CONFUSION")
print(matrices_df.to_string(index=False))

print("\nResultados guardados en:", OUTPUT)

print("\nEvaluacion exploratoria completada.")
print("No se exportaron predicciones para el visor.")