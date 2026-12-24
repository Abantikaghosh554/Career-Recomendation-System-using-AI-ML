from sqlalchemy import inspect, text
from database import engine

NEW_COLUMNS = [
    ("c_skill", "INT NOT NULL DEFAULT 0"),
    ("cpp_skill", "INT NOT NULL DEFAULT 0"),
    ("dsa_skill", "INT NOT NULL DEFAULT 0"),
    ("devops_skill", "INT NOT NULL DEFAULT 0"),
    ("git_github_skill", "INT NOT NULL DEFAULT 0"),
]


def main():
    inspector = inspect(engine)
    if "students" not in inspector.get_table_names():
        print("Table 'students' does not exist yet; start FastAPI once to create it.")
        return

    existing = {col["name"].lower() for col in inspector.get_columns("students")}

    with engine.begin() as conn:
        for col_name, col_def in NEW_COLUMNS:
            if col_name.lower() in existing:
                print(f"Already exists: {col_name}")
                continue
            conn.execute(text(f"ALTER TABLE students ADD COLUMN {col_name} {col_def}"))
            print(f"Added column: {col_name}")

    updated = [col["name"] for col in inspect(engine).get_columns("students")]
    print(f"\nMigration complete. Total columns in 'students': {len(updated)}")
    print("Skill columns verified:", [name for name, _ in NEW_COLUMNS if name in updated])


if __name__ == "__main__":
    main()
