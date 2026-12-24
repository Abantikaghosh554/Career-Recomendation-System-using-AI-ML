from fastapi import APIRouter, HTTPException
from models.db_models import CareerDB
from database import SessionLocal

router = APIRouter()


@router.get("/careers")
def get_careers():
    db = SessionLocal()
    try:
        careers = db.query(CareerDB).all()
        return [
            {
                "id": career.id,
                "name": career.name,
                "description": career.description,
                "required_skills": career.required_skills,
            }
            for career in careers
        ]
    finally:
        db.close()


@router.get("/careers/{career_id}")
def get_career(career_id: int):
    db = SessionLocal()
    try:
        career = db.query(CareerDB).filter(CareerDB.id == career_id).first()
        if career is None:
            raise HTTPException(status_code=404, detail="Career not found")

        return {
            "id": career.id,
            "name": career.name,
            "description": career.description,
            "required_skills": career.required_skills,
        }
    finally:
        db.close()