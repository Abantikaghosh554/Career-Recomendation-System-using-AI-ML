from fastapi import APIRouter, HTTPException, Request
from database import SessionLocal
from ml.predict import load_metrics, predict_from_student
from ml.schema import CAREER_CLASSES, DATA_NOTE, FEATURE_COLUMNS
from models.db_models import CareerDB
from models.student import Student

router = APIRouter()


@router.get("/ml/info")
def get_ml_info(request: Request):
    bundle = getattr(request.app.state, "ml_bundle", None)
    metrics = load_metrics()
    return {
        "loaded": bundle is not None,
        "model_name": bundle["model_name"] if bundle else None,
        "model_version": bundle["model_version"] if bundle else None,
        "feature_count": len(FEATURE_COLUMNS),
        "features": FEATURE_COLUMNS,
        "classes": CAREER_CLASSES,
        "data_note": DATA_NOTE,
        "metrics": metrics,
    }


@router.post("/recommend/ml")
def recommend_career_ml(student: Student, request: Request):
    bundle = getattr(request.app.state, "ml_bundle", None)
    if bundle is None:
        raise HTTPException(
            status_code=503,
            detail="ML model is not loaded. Run backend/ml/train_pipeline.py and restart the server.",
        )

    prediction = predict_from_student(bundle, student)

    db = SessionLocal()
    try:
        career_rows = (
            db.query(CareerDB)
            .filter(CareerDB.name.in_(bundle["classes"]))
            .all()
        )
        career_map = {row.name: row.id for row in career_rows}
    finally:
        db.close()

    predicted_name = prediction["predicted_career"]
    top_predictions = [
        {
            "career_id": career_map.get(item["name"]),
            "name": item["name"],
            "probability": item["probability"],
        }
        for item in prediction["ranked"][:4]
    ]
    all_probabilities = {
        item["name"]: item["probability"] for item in prediction["ranked"]
    }

    return {
        "model_name": prediction["model_name"],
        "model_version": prediction["model_version"],
        "career_id": career_map.get(predicted_name),
        "predicted_career": predicted_name,
        "confidence": prediction["confidence"],
        "top_predictions": top_predictions,
        "all_probabilities": all_probabilities,
        "data_note": prediction["data_note"],
    }
