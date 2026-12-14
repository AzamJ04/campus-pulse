"""Model definitions for Campus Pulse."""

from typing import Dict

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from src.config import RANDOM_STATE


class ZeroIndexedXGBClassifier(BaseEstimator, ClassifierMixin):
    """Scikit-learn wrapper around XGBClassifier that supports string/non-zero labels."""

    def __init__(
        self,
        n_estimators: int = 150,
        max_depth: int = 3,
        learning_rate: float = 0.05,
        subsample: float = 0.9,
        colsample_bytree: float = 0.9,
        reg_lambda: float = 2.0,
        random_state: int = RANDOM_STATE,
    ) -> None:
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.subsample = subsample
        self.colsample_bytree = colsample_bytree
        self.reg_lambda = reg_lambda
        self.random_state = random_state

    def fit(self, X, y):
        """Fit XGBClassifier by encoding sorted class labels to 0-based indices."""
        y_arr = np.asarray(y)
        self.classes_ = np.sort(np.unique(y_arr))
        self._label_to_idx = {label: idx for idx, label in enumerate(self.classes_)}
        self._idx_to_label = {idx: label for idx, label in enumerate(self.classes_)}

        y_encoded = np.array([self._label_to_idx[val] for val in y_arr], dtype=int)
        self.estimator_ = XGBClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            subsample=self.subsample,
            colsample_bytree=self.colsample_bytree,
            reg_lambda=self.reg_lambda,
            random_state=self.random_state,
            eval_metric="mlogloss",
        )
        self.estimator_.fit(X, y_encoded)
        return self

    def predict(self, X):
        """Predict original Stress_Level category labels."""
        encoded_preds = self.estimator_.predict(X)
        return np.array([self._idx_to_label[int(idx)] for idx in encoded_preds])

    def predict_proba(self, X):
        """Return class probability estimates aligned with self.classes_."""
        return self.estimator_.predict_proba(X)


def build_candidate_models(random_state: int = RANDOM_STATE) -> Dict[str, Pipeline]:
    """Build Random Forest and XGBoost pipelines with training-only imputation."""
    random_forest_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=6,
                    min_samples_leaf=8,
                    random_state=random_state,
                ),
            ),
        ]
    )

    xgboost_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "classifier",
                ZeroIndexedXGBClassifier(
                    n_estimators=150,
                    max_depth=3,
                    learning_rate=0.05,
                    subsample=0.9,
                    colsample_bytree=0.9,
                    reg_lambda=2.0,
                    random_state=random_state,
                ),
            ),
        ]
    )

    return {
        "Random Forest": random_forest_pipeline,
        "XGBoost": xgboost_pipeline,
    }
