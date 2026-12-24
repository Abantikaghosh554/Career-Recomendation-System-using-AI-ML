# Cognivance - Career Recommendation System

Full-stack web application built with **FastAPI**, **Pydantic v2**, **SQLAlchemy / MySQL**, and **React (Vite)** that evaluates a student's skill profile across seven technology career paths and serves full learning roadmaps directly from MySQL.

---

## Key Features

- **Validated Profile Input:** `StudentForm` collects education, CGPA (`0.0-10.0`), interest, experience, and `1-10` ratings across **23 persisted skill fields** (19 technical + 4 general; unselected skills default to `0`).
- **Weighted Normalized Scoring Engine:** `POST /recommend` computes exact weighted match percentages (`weighted_raw / weighted_max * 100`) using Python `Fraction` arithmetic so roles with more skills do not dominate raw sums. Core technical skills carry weight `2` (or `3` for combined `networking_cybersecurity_skill` in Cybersecurity Analyst), while supporting technical skills and general skills (including `communication`) carry weight `1`.
- **No Single-Language Penalty:** `Software Engineer` evaluates `max(java_skill, cpp_skill, c_skill)` as its core programming-language slot.
- **Deterministic Tie-Breaking:** Ties are ordered by exact match ratio, then weighted raw points, then alphabetically, and surfaced explicitly via `is_tie` and `tied_careers`.
- **Database-Driven Career Guides:** `careers` stores each role's full guide (`tagline`, `overview`, `where_to_study`, `certifications`, `youtube_links`, `future_roadmap`, `improvement_tips`) in MySQL. `GET /careers/{career_id}` returns the canonical record (HTTP `404` when missing), and `CareerDetails` renders it directly with a `localStorage`-backed progress checklist.
- **Clean Error & Session Handling:** Database writes run inside `try / except / rollback / finally` blocks so sessions always close and partial writes roll back on failure.

---

## Project Structure

```text
Career-Recomendation-System-using-AI-ML/
|-- backend/
|   |-- main.py                         # FastAPI entry point & CORS config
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
|   |   \-- recommendation_routes.py    # POST /recommend
|   \-- ml/                             # Offline exploratory ML prototype (not wired live)
\-- frontend/
    \-- src/
        |-- App.jsx                     # React Router routes
        |-- services/api.js             # Axios API client
        \-- pages/
            |-- Home.jsx
            |-- StudentForm.jsx         # /form
            |-- Recommendation.jsx      # /recommendation
            |-- CareerDetails.jsx       # /career/:careerId (100% API-driven)
            \-- About.jsx               # /about
```

---

## Live Scored Careers (7)

The live scoring engine evaluates **7** technology careers mapped to columns in `students`:

| Career | Max Weighted Points | Weighted Formula (`skill * weight`) |
| :--- | :---: | :--- |
| `Data Analyst` | 110 | `sql*2`, `data_analysis*2`, `ms_excel*1`, `power_bi*1`, `tableau*1`, `statistics*1`, `data_visualization*1`, `analytical_thinking*1`, `communication*1` |
| `Data Scientist` | 110 | `python*2`, `data_analysis*2`, `machine_learning*2`, `statistics*2`, `problem_solving*1`, `analytical_thinking*1`, `communication*1` |
| `Software Engineer` | 100 | `max(java, cpp, c)*2`, `web_development*2`, `dsa*2`, `git_github*1`, `problem_solving*1`, `logical_reasoning*1`, `communication*1` |
| `ML Engineer` | 90 | `python*2`, `machine_learning*2`, `dsa*1`, `git_github*1`, `problem_solving*1`, `logical_reasoning*1`, `communication*1` |
| `Cloud Engineer` | 80 | `cloud_computing*2`, `devops*2`, `networking_cybersecurity*1`, `git_github*1`, `problem_solving*1`, `communication*1` |
| `Database Administrator` | 60 | `sql*2`, `database_management*2`, `logical_reasoning*1`, `communication*1` |
| `Cybersecurity Analyst` | 60 | `networking_cybersecurity*3`, `logical_reasoning*1`, `problem_solving*1`, `communication*1` |

`backend/add_careers.py` seeds those 7 careers plus 10 additional reference entries (17 rows total in `careers`). Those 10 non-IT entries are not scored by `POST /recommend` because `students` captures technical and core aptitude ratings.

---

## API Endpoints

| Method | Path | Behavior |
| :--- | :--- | :--- |
| `GET` | `/` | Backend health/welcome message |
| `POST` | `/students` | Validates and persists all 23 skill fields in `students` |
| `GET` | `/careers` | Lists all seeded career summaries (`CareerSummary`, including `tagline` and `has_guide`) |
| `GET` | `/careers/{career_id}` | Returns full guide details (`CareerDetail`) from MySQL, or HTTP `404` if missing |
| `POST` | `/recommend` | Validates bounds (`422` on invalid input), computes weighted normalized scores across 7 careers, persists student profile, returns `student_id`, `career_id`, `recommended_career`, `career_scores`, `raw_scores`, `max_scores`, `top_matches`, `is_tie`, and `tied_careers` |

---

## Local Setup

### 1. Backend (FastAPI + MySQL 8)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env       # then fill in your MySQL credentials
python add_careers.py             # seeds missing careers without duplicating existing rows
python migrate_add_skills.py      # adds newer skill columns safely on existing DBs
python migrate_career_guides.py   # adds guide JSON columns & backfills all 17 guides
python -m uvicorn main:app --reload
```

Backend runs at `http://127.0.0.1:8000` (interactive OpenAPI docs at `/docs`).

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`. Both `http://localhost:5173` and `http://127.0.0.1:5173` are allowed in CORS inside `backend/main.py`.

---

## Offline ML Prototype (`backend/ml/`) - Current Limitation

The `backend/ml/` directory contains an exploratory **Random Forest** experiment trained on synthetic profiles (`generate_training_data.py` repeats each profile row from `career_profiles.csv` 300 times with randomized `CGPA`, `Problem Solving`, and `Communication`).

- It is **intentionally not wired into the live `/recommend` endpoint** due to a schema mismatch (`predict.py` expects `Specialization` and `Certifications` columns not collected by the web form) and deterministic label leakage (categorical columns map 1-to-1 to the target label).

Future ML work would require real or noise-injected labeled data, aligned web-form features, stratified cross-validation with a confusion matrix, and path-safe model loading at startup.
