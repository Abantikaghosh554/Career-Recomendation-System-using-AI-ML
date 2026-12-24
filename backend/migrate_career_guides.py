import json
from pathlib import Path
from sqlalchemy import inspect, text
from database import SessionLocal, engine
from models.db_models import CareerDB

NEW_COLUMNS = [
    ("tagline", "VARCHAR(300) NULL"),
    ("overview", "TEXT NULL"),
    ("where_to_study", "JSON NULL"),
    ("certifications", "JSON NULL"),
    ("youtube_links", "JSON NULL"),
    ("future_roadmap", "JSON NULL"),
    ("improvement_tips", "JSON NULL"),
]


def ensure_columns():
    inspector = inspect(engine)
    if "careers" not in inspector.get_table_names():
        raise RuntimeError("Table 'careers' does not exist yet. Start FastAPI or run add_careers.py first.")

    existing = {col["name"].lower() for col in inspector.get_columns("careers")}
    with engine.begin() as conn:
        for col_name, col_def in NEW_COLUMNS:
            if col_name.lower() in existing:
                print(f"Column already exists: {col_name}")
                continue
            conn.execute(text(f"ALTER TABLE careers ADD COLUMN {col_name} {col_def}"))
            print(f"Added column: {col_name}")


def backfill_guides():
    guides_path = Path(__file__).resolve().parent / "data" / "career_guides.json"
    if not guides_path.exists():
        raise FileNotFoundError(f"Missing seed file: {guides_path}")

    with guides_path.open("r", encoding="utf-8") as f:
        guides = json.load(f)

    db = SessionLocal()
    try:
        rows = db.query(CareerDB).all()
        by_name = {row.name: row for row in rows}

        updated = []
        missing_in_db = []

        for career_name, guide in guides.items():
            row = by_name.get(career_name)
            if row is None:
                missing_in_db.append(career_name)
                continue

            row.tagline = guide.get("tagline")
            row.overview = guide.get("overview")
            row.where_to_study = guide.get("whereToStudy", [])
            row.certifications = guide.get("certifications", [])
            row.youtube_links = guide.get("youtubeLinks", [])
            row.future_roadmap = guide.get("futureRoadmap", [])
            row.improvement_tips = guide.get("improvementTips", [])
            updated.append(career_name)

        db.commit()

        without_guides = [row.name for row in rows if row.name not in guides]
        print(f"\nBackfill complete: updated {len(updated)}/{len(rows)} careers in MySQL.")
        if missing_in_db:
            print("Guide entries with no matching row in 'careers':", missing_in_db)
        if without_guides:
            print("Careers in DB without rich guides (will use basic overview fallback):", without_guides)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    ensure_columns()
    backfill_guides()
