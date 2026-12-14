"""Model training, evaluation, comparison, and persistence."""

import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate

from src.config import CV_FOLDS, RANDOM_STATE, STRESS_CLASSES


@dataclass
class EvaluationResult:
    """Stores evaluation metrics and the fitted model for comparison."""

    name: str
    model: Any
    train_accuracy: float
    train_macro_f1: float
    cv_macro_f1_mean: float
    cv_macro_f1_std: float
    test_accuracy: float
    test_macro_f1: float
    confusion_mat: np.ndarray
    report_text: str


def evaluate_baseline(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> Dict[str, float]:
    """Compute a majority-class baseline on the test set for reference."""
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_train, y_train)
    preds = dummy.predict(X_test)
    return {
        "accuracy": float(accuracy_score(y_test, preds)),
        "macro_f1": float(f1_score(y_test, preds, average="macro", zero_division=0)),
    }


def train_and_evaluate_model(
    name: str,
    model: Any,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    cv_folds: int = CV_FOLDS,
    random_state: int = RANDOM_STATE,
) -> EvaluationResult:
    """Run stratified CV on training data, fit on full X_train, and score X_test."""
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
    cv_scores = cross_validate(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring={"macro_f1": "f1_macro"},
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    train_preds = model.predict(X_train)
    test_preds = model.predict(X_test)

    train_acc = float(accuracy_score(y_train, train_preds))
    train_f1 = float(f1_score(y_train, train_preds, average="macro", zero_division=0))
    test_acc = float(accuracy_score(y_test, test_preds))
    test_f1 = float(f1_score(y_test, test_preds, average="macro", zero_division=0))

    cm = confusion_matrix(y_test, test_preds, labels=STRESS_CLASSES)
    report = classification_report(
        y_test,
        test_preds,
        labels=STRESS_CLASSES,
        digits=4,
        zero_division=0,
    )

    return EvaluationResult(
        name=name,
        model=model,
        train_accuracy=train_acc,
        train_macro_f1=train_f1,
        cv_macro_f1_mean=float(np.mean(cv_scores["test_macro_f1"])),
        cv_macro_f1_std=float(np.std(cv_scores["test_macro_f1"])),
        test_accuracy=test_acc,
        test_macro_f1=test_f1,
        confusion_mat=cm,
        report_text=report,
    )


def format_confusion_matrix(cm: np.ndarray, labels: List[str] = STRESS_CLASSES) -> str:
    """Format a confusion matrix with true (rows) and predicted (columns) category labels."""
    corner = "True \\ Pred"
    header = f"{corner:<11} | " + " ".join(f"{lbl:>7}" for lbl in labels)
    separator = "-" * len(header)
    lines = [header, separator]
    for label, row in zip(labels, cm):
        row_str = " ".join(f"{val:>7}" for val in row)
        lines.append(f"  {label:<9} | {row_str}")
    return "\n".join(lines)


def print_comparison(
    results: List[EvaluationResult],
    baseline: Dict[str, float],
) -> None:
    """Print model comparison table, overfitting check, and confusion matrices."""
    print("\n=== Model Comparison (3-Class: Low / Medium / High) ===")
    print(
        f"Majority-Class Baseline -> Accuracy: {baseline['accuracy']:.4f} | "
        f"Macro F1: {baseline['macro_f1']:.4f}\n"
    )

    header = (
        f"{'Model':<16} | {'Train Acc':>9} | {'Test Acc':>8} | "
        f"{'Train F1':>8} | {'CV F1 (5-fold)':>15} | {'Test Macro F1':>13}"
    )
    print(header)
    print("-" * len(header))
    for res in results:
        cv_str = f"{res.cv_macro_f1_mean:.4f} ± {res.cv_macro_f1_std:.4f}"
        print(
            f"{res.name:<16} | {res.train_accuracy:>9.4f} | {res.test_accuracy:>8.4f} | "
            f"{res.train_macro_f1:>8.4f} | {cv_str:>15} | {res.test_macro_f1:>13.4f}"
        )

    for res in results:
        print(f"\n--- {res.name}: Confusion Matrix (Test Set) ---")
        print(format_confusion_matrix(res.confusion_mat))
        print(f"\n--- {res.name}: Classification Report (Test Set) ---")
        print(res.report_text)


def select_best_model(results: List[EvaluationResult]) -> EvaluationResult:
    """Select the model with the highest test macro F1-score (tie-break: accuracy)."""
    return max(results, key=lambda r: (r.test_macro_f1, r.test_accuracy))


def save_model(model: Any, output_path: Path) -> None:
    """Persist the winning model pipeline to disk using pickle."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        pickle.dump(model, f)
