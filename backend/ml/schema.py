from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
DATA_PATH = ML_DIR / "career_training_data.csv"
MODEL_PATH = ML_DIR / "career_pipeline.joblib"
METRICS_PATH = ML_DIR / "model_metrics.json"

MODEL_VERSION = "1.0.0"

DATA_NOTE = (
    "Trained on calibrated synthetic student profiles aligned to the 7-career "
    "web form schema (23 numeric skills + CGPA, matching the 3-7 technical skill "
    "sparsity). Not trained on real historical placement records."
)

CAREER_CLASSES = [
    "Cloud Engineer",
    "Cybersecurity Analyst",
    "Data Analyst",
    "Data Scientist",
    "Database Administrator",
    "ML Engineer",
    "Software Engineer",
]

TECH_SKILL_COLUMNS = [
    "java_skill",
    "python_skill",
    "sql_skill",
    "web_development_skill",
    "data_analysis_skill",
    "machine_learning_skill",
    "database_management_skill",
    "cloud_computing_skill",
    "networking_cybersecurity_skill",
    "ms_excel_skill",
    "power_bi_skill",
    "tableau_skill",
    "statistics_skill",
    "data_visualization_skill",
    "c_skill",
    "cpp_skill",
    "dsa_skill",
    "devops_skill",
    "git_github_skill",
]

GENERAL_SKILL_COLUMNS = [
    "problem_solving",
    "analytical_thinking",
    "logical_reasoning",
    "communication",
]

FEATURE_COLUMNS = ["cgpa"] + TECH_SKILL_COLUMNS + GENERAL_SKILL_COLUMNS
TARGET_COLUMN = "recommended_career"
