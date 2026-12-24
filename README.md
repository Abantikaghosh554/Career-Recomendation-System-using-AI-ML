# Cognivance - Career Recommendation System

Full-stack web application built with **FastAPI**, **Pydantic v2**, **SQLAlchemy / MySQL 8**, **scikit-learn**, and **React (Vite)**. It combines a deterministic weighted scoring engine with a supervised ML comparison classifier on the same **7 technology careers** and **23 numeric skill fields + CGPA**, serving full learning roadmaps directly from MySQL.

---

## Dual-Engine Architecture

1. **Rule-Based Scoring Engine (`POST /recommend`):** Primary deterministic engine. Computes exact weighted match percentages (`weighted_raw / weighted_max * 100`) using Python `Fraction` arithmetic so roles with more skills do not dominate raw sums. Persists the submitted student profile to MySQL (`students`).
   - Core technical skills carry weight `2` (or `3` for combined `networking_cybersecurity_skill` in Cybersecurity Analyst); supporting technical and general skills (including `communication`) carry weight `1`.
   - `Software Engineer` evaluates `max(java_skill, cpp_skill, c_skill)` as its programming-language slot so polyglot or non-Java candidates are not penalized.
   - Deterministic tie-breaking orders ties by exact ratio, weighted raw points, then alphabetically (`is_tie` and `tied_careers`).
2. **ML Comparison Classifier (`POST /recommend/ml`):** Stateless (read-only) endpoint sharing the same `Student` Pydantic v2 schema and 7 tech career classes. Loads `backend/ml/career_pipeline.joblib` once during FastAPI `lifespan` startup using `pathlib`-safe paths, returns class probabilities across all 7 careers, and fails cleanly with HTTP `503` if the bundle is missing.
3. **Database-Driven Career Guides (`GET /careers/{career_id}`):** `careers` stores `tagline`, `overview`, `where_to_study`, `certifications`, `youtube_links`, `future_roadmap`, and `improvement_tips` as MySQL JSON/text columns. `CareerDetails` renders directly from the API with a `localStorage`-backed progress checklist.

---

## Project Structure

```text
Career-Recomendation-System-using-AI-ML/
|-- backend/
|   |-- main.py                         # FastAPI entry point, lifespan ML loader & CORS
|   |-- database.py                     # SQLAlchemy engine/session setup (.env)
|   |-- add_careers.py                  # Idempotent seed script (17 career rows)
|   |-- migrate_add_skills.py           # Idempotent migration for 5 CS skill columns
|   |-- migrate_career_guides.py        # Idempotent migration & JSON guide backfill
|   |-- .env.example                    # Required DB environment variable template
|   |-- requirements.txt                # Pinned Python dependencies
|   |-- data/
|   |   \-- career_guides.json          # Canonical guide seed data for all 17 careers
|   |-- models/
|   |   |-- db_models.py                # StudentDB (29 cols) & CareerDB (11 cols)
|   |   |-- student.py                  # Pydantic v2 input bounds & validation
|   |   \-- career.py                   # Pydantic v2 career summary/detail schemas
|   |-- routes/
|   |   |-- student_routes.py           # POST /students
|   |   |-- career_routes.py            # GET /careers, GET /careers/{career_id}
|   |   |-- recommendation_routes.py    # POST /recommend (rule-based + DB save)
|   |   \-- ml_routes.py                # GET /ml/info, POST /recommend/ml (stateless)
|   \-- ml/
|       |-- __init__.py
|       |-- schema.py                   # Shared feature list, classes & pathlib paths
|       |-- generate_training_data.py   # Synthetic 7-career sparse dataset generator
|       |-- train_pipeline.py           # 5-fold StratifiedKFold CV & bundle exporter
|       |-- predict.py                  # Path-safe bundle loader & inference helper
|       |-- career_training_data.csv    # 4,200 generated rows (24 features + target)
|       |-- career_pipeline.joblib      # Serialized winning scikit-learn Pipeline
|       \-- model_metrics.json          # CV, holdout metrics, confusion matrix & top features
\-- frontend/
    \-- src/
        |-- App.jsx                     # React Router routes
        |-- services/api.js             # Axios API client
        \-- pages/
            |-- Home.jsx
            |-- StudentForm.jsx         # /form (3-7 tech skills, 2-4 general skills)
            |-- Recommendation.jsx      # /recommendation (rule-based + ML comparison card)
            |-- CareerDetails.jsx       # /career/:careerId (100% API-driven)
            \-- About.jsx               # /about
```

---

## Live Scored Careers (7) vs. Seeded DB Rows (17)

Both recommendation engines (`POST /recommend` and `POST /recommend/ml`) operate on the exact same **7** technology careers:

| Career | Max Weighted Points | Rule-Based Formula (`skill * weight`) |
| :--- | :---: | :--- |
| `Data Analyst` | 110 | `sql*2`, `data_analysis*2`, `ms_excel*1`, `power_bi*1`, `tableau*1`, `statistics*1`, `data_visualization*1`, `analytical_thinking*1`, `communication*1` |
| `Data Scientist` | 110 | `python*2`, `data_analysis*2`, `machine_learning*2`, `statistics*2`, `problem_solving*1`, `analytical_thinking*1`, `communication*1` |
| `Software Engineer` | 100 | `max(java, cpp, c)*2`, `web_development*2`, `dsa*2`, `git_github*1`, `problem_solving*1`, `logical_reasoning*1`, `communication*1` |
| `ML Engineer` | 90 | `python*2`, `machine_learning*2`, `dsa*1`, `git_github*1`, `problem_solving*1`, `logical_reasoning*1`, `communication*1` |
| `Cloud Engineer` | 80 | `cloud_computing*2`, `devops*2`, `networking_cybersecurity*1`, `git_github*1`, `problem_solving*1`, `communication*1` |
| `Database Administrator` | 60 | `sql*2`, `database_management*2`, `logical_reasoning*1`, `communication*1` |
| `Cybersecurity Analyst` | 60 | `networking_cybersecurity*3`, `logical_reasoning*1`, `problem_solving*1`, `communication*1` |

`backend/add_careers.py` seeds those 7 careers plus 10 additional non-IT reference rows (17 rows total in `careers`, all with guides in MySQL). Those 10 non-IT roles are browsable via `/careers/{career_id}` but are not scored by either engine because `students` collects technical and core aptitude ratings.

---

## ML Pipeline Evaluation & Data Limitation

- **Features (24):** `cgpa` + 19 technical skills + 4 general skills (exact match to `StudentForm.jsx`).
- **Dataset:** `4,200` rows (`3,360` train / `840` holdout test), `0` exact duplicates, median `5.00` non-zero technical skills per row (range `3-10`, matching the form's `3-7` skill cap plus denser API samples), overlapping secondary skills, and `6%` confuser label noise between adjacent tracks (`Cloud <-> Cyber`, `Data Scientist <-> ML Engineer`, `Data Analyst <-> Data Scientist`, `DBA <-> Cyber/Cloud`).
- **5-Fold StratifiedKFold CV (training split only):**

| Model | CV Accuracy | CV Macro-F1 | Selected |
| :--- | :---: | :---: | :---: |
| `LogisticRegression` (`StandardScaler` + linear baseline) | `0.8432 +/- 0.0058` | `0.8434 +/- 0.0056` | Baseline |
| `RandomForestClassifier` (300 trees, `max_depth=14`, `min_samples_leaf=2`) | `0.8461 +/- 0.0039` | `0.8459 +/- 0.0038` | Yes (`+0.0025` Macro-F1) |

- **Holdout Test (`840` rows):** Accuracy **`0.8321`**, Macro-F1 **`0.8321`** (note: the `0.0025` CV Macro-F1 margin between Random Forest and Logistic Regression is within normal fold-to-fold variance).
- **Per-Class Holdout F1:** Data Analyst `0.917`, Software Engineer `0.901`, Database Administrator `0.850`, Data Scientist `0.810`, ML Engineer `0.802`, Cybersecurity Analyst `0.787`, Cloud Engineer `0.757`.
- **Important Limitation:** Training profiles are calibrated **synthetic data** aligned to the web form schema—not real historical student placement records. The ML endpoint demonstrates end-to-end model training, validation, probability estimation, and safe serving; it should not be treated as a validated predictor of real-world hiring outcomes.

---

## API Endpoints

| Method | Path | Behavior |
| :--- | :--- | :--- |
| `GET` | `/` | Backend health/welcome message |
| `POST` | `/students` | Validates and persists all 23 skill fields in `students` |
| `GET` | `/careers` | Lists all 17 seeded career summaries (`CareerSummary`, including `tagline` and `has_guide`) |
| `GET` | `/careers/{career_id}` | Returns full guide details (`CareerDetail`) from MySQL, or HTTP `404` if missing |
| `POST` | `/recommend` | Validates bounds (`422` on invalid input), computes weighted normalized scores across 7 careers, persists student profile, returns `student_id`, `career_id`, `recommended_career`, `career_scores`, `raw_scores`, `max_scores`, `top_matches`, `is_tie`, and `tied_careers` |
| `POST` | `/recommend/ml` | Stateless ML inference on the same `Student` schema; returns `model_name`, `model_version`, `career_id`, `predicted_career`, `confidence`, `top_predictions`, `all_probabilities`, and `data_note` (`503` if bundle is absent) |
| `GET` | `/ml/info` | Returns ML bundle load status, features, classes, `data_note`, and `model_metrics.json` |

---

## Local Setup

### 1. Backend (FastAPI + MySQL 8 + ML Pipeline)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env            # fill in your MySQL credentials
python add_careers.py                  # seeds missing careers without duplicating rows
python migrate_add_skills.py           # adds newer skill columns safely on existing DBs
python migrate_career_guides.py        # adds guide JSON columns & backfills all 17 guides
python ml/generate_training_data.py    # optional: regenerate synthetic 4,200-row dataset
python ml/train_pipeline.py            # optional: retrain, cross-validate & save bundle
python -m uvicorn main:app --reload
```

Backend runs at `http://127.0.0.1:8000` (OpenAPI docs at `/docs`).

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`. Both `http://localhost:5173` and `http://127.0.0.1:5173` are allowed in CORS inside `backend/main.py`.
