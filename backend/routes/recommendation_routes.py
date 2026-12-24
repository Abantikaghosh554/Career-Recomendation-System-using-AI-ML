from fractions import Fraction
from typing import Any, Dict

from fastapi import APIRouter, HTTPException
from models.student import Student
from models.db_models import StudentDB, CareerDB
from database import SessionLocal

router = APIRouter()

MAX_SKILL_RATING = 10


def _calculate_career_metrics(student: Student) -> Dict[str, Dict[str, Any]]:
    core_lang = max(student.java_skill, student.cpp_skill, student.c_skill)

    # Integer weights: 2 = core skill, 3 = combined domain slot, 1 = supporting/general
    career_skill_weights = {
        "Software Engineer": [
            (core_lang, 2),
            (student.web_development_skill, 2),
            (student.dsa_skill, 2),
            (student.git_github_skill, 1),
            (student.problem_solving, 1),
            (student.logical_reasoning, 1),
            (student.communication, 1),
        ],
        "Data Analyst": [
            (student.sql_skill, 2),
            (student.data_analysis_skill, 2),
            (student.ms_excel_skill, 1),
            (student.power_bi_skill, 1),
            (student.tableau_skill, 1),
            (student.statistics_skill, 1),
            (student.data_visualization_skill, 1),
            (student.analytical_thinking, 1),
            (student.communication, 1),
        ],
        "Data Scientist": [
            (student.python_skill, 2),
            (student.data_analysis_skill, 2),
            (student.machine_learning_skill, 2),
            (student.statistics_skill, 2),
            (student.problem_solving, 1),
            (student.analytical_thinking, 1),
            (student.communication, 1),
        ],
        "ML Engineer": [
            (student.python_skill, 2),
            (student.machine_learning_skill, 2),
            (student.dsa_skill, 1),
            (student.git_github_skill, 1),
            (student.problem_solving, 1),
            (student.logical_reasoning, 1),
            (student.communication, 1),
        ],
        "Database Administrator": [
            (student.sql_skill, 2),
            (student.database_management_skill, 2),
            (student.logical_reasoning, 1),
            (student.communication, 1),
        ],
        "Cloud Engineer": [
            (student.cloud_computing_skill, 2),
            (student.devops_skill, 2),
            (student.networking_cybersecurity_skill, 1),
            (student.git_github_skill, 1),
            (student.problem_solving, 1),
            (student.communication, 1),
        ],
        "Cybersecurity Analyst": [
            (student.networking_cybersecurity_skill, 3),
            (student.logical_reasoning, 1),
            (student.problem_solving, 1),
            (student.communication, 1),
        ],
    }

    metrics: Dict[str, Dict[str, Any]] = {}
    for career_name, weighted_skills in career_skill_weights.items():
        raw_score = sum(value * weight for value, weight in weighted_skills)
        max_score = sum(MAX_SKILL_RATING * weight for _, weight in weighted_skills)
        ratio = Fraction(raw_score, max_score)
        metrics[career_name] = {
            "raw": raw_score,
            "max": max_score,
            "ratio": ratio,
            "percentage": round(float(ratio * 100), 1),
        }
    return metrics


@router.post("/recommend")
def recommend_career(student: Student):
    db = SessionLocal()

    try:
        metrics = _calculate_career_metrics(student)

        ranked = sorted(
            metrics.items(),
            key=lambda item: (-item[1]["ratio"], -item[1]["raw"], item[0]),
        )

        recommended_name, best_metric = ranked[0]
        tied_careers = [
            name for name, m in ranked if m["ratio"] == best_metric["ratio"]
        ]

        career_rows = (
            db.query(CareerDB)
            .filter(CareerDB.name.in_(list(metrics.keys())))
            .all()
        )
        career_map = {row.name: row for row in career_rows}

        if recommended_name not in career_map:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"Career '{recommended_name}' not found in careers table. "
                    "Run add_careers.py to seed missing careers."
                ),
            )

        career_record = career_map[recommended_name]

        new_student = StudentDB(
            name=student.name,
            education=student.education,
            cgpa=student.cgpa,
            java_skill=student.java_skill,
            python_skill=student.python_skill,
            sql_skill=student.sql_skill,
            web_development_skill=student.web_development_skill,
            data_analysis_skill=student.data_analysis_skill,
            machine_learning_skill=student.machine_learning_skill,
            database_management_skill=student.database_management_skill,
            cloud_computing_skill=student.cloud_computing_skill,
            networking_cybersecurity_skill=student.networking_cybersecurity_skill,
            ms_excel_skill=student.ms_excel_skill,
            power_bi_skill=student.power_bi_skill,
            tableau_skill=student.tableau_skill,
            statistics_skill=student.statistics_skill,
            data_visualization_skill=student.data_visualization_skill,
            c_skill=student.c_skill,
            cpp_skill=student.cpp_skill,
            dsa_skill=student.dsa_skill,
            devops_skill=student.devops_skill,
            git_github_skill=student.git_github_skill,
            problem_solving=student.problem_solving,
            analytical_thinking=student.analytical_thinking,
            logical_reasoning=student.logical_reasoning,
            communication=student.communication,
            interest=student.interest,
            experience=student.experience,
        )

        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        career_scores = {name: m["percentage"] for name, m in ranked}
        raw_scores = {name: m["raw"] for name, m in ranked}
        max_scores = {name: m["max"] for name, m in ranked}
        top_matches = [
            {
                "career_id": career_map[name].id if name in career_map else None,
                "name": name,
                "score": m["percentage"],
                "raw_score": m["raw"],
                "max_score": m["max"],
            }
            for name, m in ranked[:4]
        ]

        return {
            "student_id": new_student.id,
            "career_id": career_record.id,
            "recommended_career": career_record.name,
            "career_scores": career_scores,
            "raw_scores": raw_scores,
            "max_scores": max_scores,
            "top_matches": top_matches,
            "is_tie": len(tied_careers) > 1,
            "tied_careers": tied_careers,
        }

    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
