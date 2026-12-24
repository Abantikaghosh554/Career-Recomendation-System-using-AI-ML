from typing import List
from fastapi import APIRouter, HTTPException
from models.career import CareerDetail, CareerSummary
from models.db_models import CareerDB
from database import SessionLocal

router = APIRouter()


@router.get("/careers", response_model=List[CareerSummary])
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
                "tagline": career.tagline,
                "has_guide": bool(career.future_roadmap),
            }
            for career in careers
        ]
    finally:
        db.close()


@router.get("/careers/{career_id}", response_model=CareerDetail)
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
            "tagline": career.tagline,
            "overview": career.overview,
            "where_to_study": career.where_to_study or [],
            "certifications": career.certifications or [],
            "youtube_links": career.youtube_links or [],
            "future_roadmap": career.future_roadmap or [],
            "improvement_tips": career.improvement_tips or [],
        }
    finally:
        db.close()
