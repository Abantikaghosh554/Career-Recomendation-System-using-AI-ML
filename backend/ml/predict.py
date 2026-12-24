import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import joblib
import pandas as pd

try:
    from .schema import DATA_NOTE, METRICS_PATH, MODEL_PATH
except ImportError:
    from schema import DATA_NOTE, METRICS_PATH, MODEL_PATH


def load_bundle(model_path: Path = MODEL_PATH) -> Optional[Dict[str, Any]]:
    if not model_path.exists():
        return None
    bundle = joblib.load(model_path)
    if not isinstance(bundle, dict) or "pipeline" not in bundle:
        raise ValueError(f"Invalid ML bundle format at {model_path}")
    return bundle


def load_metrics(metrics_path: Path = METRICS_PATH) -> Optional[Dict[str, Any]]:
    if not metrics_path.exists():
        return None
    return json.loads(metrics_path.read_text(encoding="utf-8"))


def predict_from_student(bundle: Dict[str, Any], student: Any) -> Dict[str, Any]:
    feature_columns: List[str] = bundle["feature_columns"]
    pipeline = bundle["pipeline"]

    row = {col: float(getattr(student, col)) for col in feature_columns}
    X = pd.DataFrame([row], columns=feature_columns)

    probs = pipeline.predict_proba(X)[0]
    classes = [str(c) for c in pipeline.classes_]

    ranked = sorted(
        zip(classes, probs),
        key=lambda item: (-float(item[1]), item[0]),
    )

    return {
        "model_name": bundle["model_name"],
        "model_version": bundle["model_version"],
        "predicted_career": ranked[0][0],
        "confidence": round(float(ranked[0][1]) * 100, 1),
        "ranked": [
            {"name": name, "probability": round(float(prob) * 100, 1)}
            for name, prob in ranked
        ],
        "data_note": bundle.get("data_note", DATA_NOTE),
    }
