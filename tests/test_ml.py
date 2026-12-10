
import unittest
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from geoalerta.ml import (
    FEATURES,
    DATASET_COLUMNS,
    load_dataset,
    create_spatial_folds,
    evaluate_predictions,
    train_and_validate,
    compare_models,
    select_best_model,
)


def create_synthetic_dataset():
    """Datos artificiales exclusivos para pruebas tecnicas."""

    rng = np.random.default_rng(42)
    records = []

    for block in range(5):
        for sample in range(40):

            landslide = sample % 2

            records.append({
                "latitude": 7.35 + block * 0.01 + sample * 0.0001,
                "longitude": -72.65 + block * 0.01,
                "block_id": f"TEST_{block}",
                "elevation": rng.uniform(2200, 2800),
                "slope": rng.uniform(10, 60),
                "ndvi": rng.uniform(0.1, 0.8),
                "ndmi": rng.uniform(-0.3, 0.6),
                "bsi": rng.uniform(-0.5, 0.5),
                "landslide": landslide,
            })

    return pd.DataFrame(records, columns=DATASET_COLUMNS)


class TestGeoAlertaML(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.df = create_synthetic_dataset()

    def test_dataset_contract(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "dataset.csv"

            self.df.to_csv(path, index=False)

            loaded = load_dataset(path)

            self.assertEqual(len(loaded), 200)
            self.assertEqual(list(loaded.columns), DATASET_COLUMNS)

    def test_duplicate_coordinates(self):

        duplicated = pd.concat(
            [self.df, self.df.iloc[[0]]],
            ignore_index=True,
        )

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "dataset.csv"

            duplicated.to_csv(path, index=False)

            with self.assertRaises(ValueError):
                load_dataset(path)

    def test_spatial_folds(self):

        folds = create_spatial_folds(self.df, n_splits=5)

        self.assertEqual(len(folds), 5)

        for fold in folds:

            train_blocks = set(
                self.df.iloc[fold["train_idx"]]["block_id"]
            )

            test_blocks = set(
                self.df.iloc[fold["test_idx"]]["block_id"]
            )

            self.assertFalse(
                train_blocks.intersection(test_blocks)
            )

            self.assertTrue(fold["valid"])

    def test_invalid_spatial_folds(self):

        df = self.df.copy()

        df["landslide"] = (
            df["block_id"] == "TEST_0"
        ).astype(int)

        folds = create_spatial_folds(df, n_splits=5)

        self.assertFalse(
            any(fold["valid"] for fold in folds)
        )

    def test_metrics(self):

        y_true = [0, 0, 1, 1]
        y_score = [0.1, 0.2, 0.8, 0.9]

        metrics = evaluate_predictions(y_true, y_score)

        self.assertAlmostEqual(metrics["average_precision"], 1.0)
        self.assertAlmostEqual(metrics["precision"], 1.0)
        self.assertAlmostEqual(metrics["recall"], 1.0)
        self.assertAlmostEqual(metrics["f1"], 1.0)
        self.assertAlmostEqual(metrics["roc_auc"], 1.0)

    def test_predictor_variables(self):

        self.assertNotIn("latitude", FEATURES)
        self.assertNotIn("longitude", FEATURES)
        self.assertNotIn("block_id", FEATURES)
        self.assertNotIn("landslide", FEATURES)

    def test_complete_pipeline(self):

        metrics, diagnostics, predictions = train_and_validate(
            self.df,
            n_splits=5,
        )

        self.assertEqual(len(metrics), 15)
        self.assertEqual(len(diagnostics), 15)

        self.assertTrue(
            diagnostics["status"].eq("ok").all(),
            diagnostics.to_string(),
        )

        self.assertEqual(len(predictions), 600)

        self.assertTrue(
            predictions["susceptibility_score"]
            .between(0, 1)
            .all()
        )

        summary = compare_models(metrics)

        self.assertEqual(len(summary), 3)

        best_model = select_best_model(summary)

        self.assertIn(
            best_model,
            ["ElasticNet", "CatBoost", "XGBoost"],
        )


if __name__ == "__main__":
    unittest.main()
