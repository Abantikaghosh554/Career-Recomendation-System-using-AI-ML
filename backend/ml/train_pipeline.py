import json
from pathlib import Path
import sys
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ML_DIR = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from schema import (  # noqa: E402
    CAREER_CLASSES,
    DATA_NOTE,
    DATA_PATH,
    FEATURE_COLUMNS,
    METRICS_PATH,
    MODEL_PATH,
    MODEL_VERSION,
    TARGET_COLUMN,
)

CV_FOLDS = 5
TEST_SIZE = 0.20
RANDOM_SEED = 42


def _build_candidates():
    return {
        "LogisticRegression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=2000, alpha=1.0, random_state=RANDOM_SEED)),
        ]),
        "RandomForestClassifier": Pipeline([
            ("clf", RandomForestClassifier(
                n_estimators=300,
                max_depth=14,
                min_samples_leaf=2,
                random_state=RANDOM_SEED,
                n_jobs=-1,
            )),
        ]),
    }


def _extract_top_features(pipeline: Pipeline, top_n: int = 10):
    clf = pipeline.named_steps["clf"]
    if hasattr(clf, "feature_importances_"):
        weights = clf.feature_importances_
    elif hasattr(clf, "coef_"):
        weights = np.abs(clf.coef_).mean(axis=0)
    else:
        return []

    paired = sorted(
        zip(FEATURE_COLUMNS, weights),
        key=lambda item: float(item[1]),
        reverse=True,
    )
    return [{"feature": name, "importance": round(float(val), 4)} for name, val in paired[:top_n]]


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing training dataset: {DATA_PATH}. Run generate_training_data.py first."
        )

    df = pd.read_csv(DATA_PATH)
    missing_cols = [c for c in FEATURE_COLUMNS + [TARGET_COLUMN] if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing expected columns: {missing_cols}")

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_SEED,
    )

    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_SEED)
    candidates = _build_candidates()
    cv_summary = {}

    print(f"Loaded {len(df)} rows ({len(X_train)} train / {len(X_test)} holdout test).")
    print(f"Running {CV_FOLDS}-fold StratifiedKFold CV on training split only...\n")

    for name, pipe in candidates.items():
        scores = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring=("accuracy", "f1_macro"),
            n_jobs=1,
        )
        cv_summary[name] = {
            "cv_accuracy_mean": round(float(scores["test_accuracy"].mean()), 4),
            "cv_accuracy_std": round(float(scores["test_accuracy"].std()), 4),
            "cv_macro_f1_mean": round(float(scores["test_f1_macro"].mean()), 4),
            "cv_macro_f1_std": round(float(scores["test_f1_macro"].std()), 4),
        }
        s = cv_summary[name]
        print(
            f"  {name:24s} -> Acc: {s['cv_accuracy_mean']:.4f} +/- {s['cv_accuracy_std']:.4f} "
            f"| Macro-F1: {s['cv_macro_f1_mean']:.4f} +/- {s['cv_macro_f1_std']:.4f}"
        )

    # Select winner strictly by CV macro-F1 (never peek at holdout test set)
    best_name = max(cv_summary, key=lambda n: cv_summary[n]["cv_macro_f1_mean"])
    best_pipeline = candidates[best_name]
    best_pipeline.fit(X_train, y_train)

    y_pred = best_pipeline.predict(X_test)
    holdout_acc = round(float(accuracy_score(y_test, y_pred)), 4)
    holdout_f1 = round(float(f1_score(y_test, y_pred, average="macro")), 4)
    cm = confusion_matrix(y_test, y_pred, labels=CAREER_CLASSES)
    report_dict = classification_report(
        y_test,
        y_pred,
        labels=CAREER_CLASSES,
        output_dict=True,
        zero_division=0,
    )

    print(f"\nSelected model (by CV macro-F1): {best_name}")
    print(f"Holdout Test Accuracy: {holdout_acc:.4f} | Holdout Macro-F1: {holdout_f1:.4f}\n")
    print(classification_report(y_test, y_pred, labels=CAREER_CLASSES, digits=3, zero_division=0))
    print("Confusion Matrix (rows=actual, cols=predicted):")
    print(pd.DataFrame(cm, index=CAREER_CLASSES, columns=CAREER_CLASSES).to_string())

    bundle = {
        "pipeline": best_pipeline,
        "model_name": best_name,
        "model_version": MODEL_VERSION,
        "feature_columns": FEATURE_COLUMNS,
        "classes": [str(c) for c in best_pipeline.classes_],
        "data_note": DATA_NOTE,
    }
    joblib.dump(bundle, MODEL_PATH, compress=3)

    metrics = {
        "selected_model": best_name,
        "model_version": MODEL_VERSION,
        "dataset_rows": int(len(df)),
        "duplicate_rows": int(df.duplicated().sum()),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "feature_count": len(FEATURE_COLUMNS),
        "features": FEATURE_COLUMNS,
        "classes": CAREER_CLASSES,
        "cv_folds": CV_FOLDS,
        "cv_results": cv_summary,
        "holdout_accuracy": holdout_acc,
        "holdout_macro_f1": holdout_f1,
        "per_class_report": {
            cls: {
                "precision": round(float(report_dict[cls]["precision"]), 4),
                "recall": round(float(report_dict[cls]["recall"]), 4),
                "f1_score": round(float(report_dict[cls]["f1-score"]), 4),
                "support": int(report_dict[cls]["support"]),
            }
            for cls in CAREER_CLASSES
        },
        "confusion_matrix": {
            "labels": CAREER_CLASSES,
            "matrix": cm.tolist(),
        },
        "top_features": _extract_top_features(best_pipeline, top_n=10),
        "data_note": DATA_NOTE,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    print(f"\nSaved pipeline bundle: {MODEL_PATH} ({MODEL_PATH.stat().st_size / 1024:.1f} KB)")
    print(f"Saved metrics report:  {METRICS_PATH}")


if __name__ == "__main__":
    main()
