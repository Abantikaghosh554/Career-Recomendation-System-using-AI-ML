from fastapi import APIRouter
from models.student import Student
from models.db_models import StudentDB
from database import SessionLocal

router = APIRouter()


@router.post("/students")
def create_student(student: Student):
    db = SessionLocal()
    try:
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

        return {
            "message": "Student saved successfully",
            "student_id": new_student.id,
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
