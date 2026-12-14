"""Campus Pulse training entry point: 3-class stress model comparison and export."""

from src.config import DATA_PATH, DEMO_DISCLAIMER, MODEL_PATH
from src.data_loader import load_dataset, split_dataset, validate_and_clean
from src.evaluator import (
    evaluate_baseline,
    print_comparison,
    save_model,
    select_best_model,
    train_and_evaluate_model,
)
from src.models import build_candidate_models


def main() -> None:
    """Train Random Forest and XGBoost on 3 stress classes and save the best model."""
    print("============================================================")
    print("Campus Pulse - 3-Class Stress Model Training (Low / Medium / High)")
    print(DEMO_DISCLAIMER)
    print("============================================================")

    raw_df = load_dataset(DATA_PATH)
    clean_df = validate_and_clean(raw_df)
    X_train, X_test, y_train, y_test = split_dataset(clean_df)

    baseline = evaluate_baseline(X_train, y_train, X_test, y_test)
    candidates = build_candidate_models()

    results = []
    for name, pipeline in candidates.items():
        print(f"\nTraining {name}...")
        result = train_and_evaluate_model(
            name=name,
            model=pipeline,
            X_train=X_train,
            y_train=y_train,
            X_test=X_test,
            y_test=y_test,
        )
        results.append(result)

    print_comparison(results, baseline)

    best = select_best_model(results)
    save_model(best.model, MODEL_PATH)

    print("============================================================")
    print(
        f"Best Model Selected: {best.name} "
        f"(Test Macro F1: {best.test_macro_f1:.4f}, Test Accuracy: {best.test_accuracy:.4f})"
    )
    print(f"Saved model to: {MODEL_PATH}")
    print("============================================================")


if __name__ == "__main__":
    main()
