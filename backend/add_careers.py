from database import SessionLocal
from models.db_models import CareerDB


careers = [
    {
        "name": "ML Engineer",
        "description": "Builds and deploys machine learning models and predictive systems.",
        "required_skills": "Python, Machine Learning, SQL"
    },
    {
        "name": "Data Scientist",
        "description": "Analyzes data and develops machine learning models to solve problems.",
        "required_skills": "Python, Machine Learning, Data Analysis"
    },
    {
        "name": "Data Analyst",
        "description": "Analyzes data and creates reports to support business decisions.",
        "required_skills": "Python, SQL, Data Analysis"
    },
    {
        "name": "Software Engineer",
        "description": "Designs, builds, tests, and maintains reliable software applications and backend systems.",
        "required_skills": "Java, Web Development, Problem Solving, Logical Reasoning"
    },
    {
        "name": "Database Administrator",
        "description": "Manages, secures, backs up, and optimizes relational database systems for performance and reliability.",
        "required_skills": "SQL, Database Management, Logical Reasoning"
    },
    {
        "name": "Cloud Engineer",
        "description": "Designs, deploys, and maintains scalable cloud infrastructure, networking, and automated deployments.",
        "required_skills": "Cloud Computing, Networking, Problem Solving"
    },
    {
        "name": "Cybersecurity Analyst",
        "description": "Monitors networks and systems, detects threats, and implements safeguards to protect data and infrastructure.",
        "required_skills": "Networking, Cybersecurity, Logical Reasoning, Problem Solving"
    },
    {
        "name": "Business Analyst",
        "description": "Analyzes business requirements and data to support organizational decisions.",
        "required_skills": "Data Analysis, Communication, MS Office"
    },
    {
        "name": "Financial Analyst",
        "description": "Analyzes financial data and prepares financial reports and forecasts.",
        "required_skills": "Financial Analysis, Accounting, Excel"
    },
    {
        "name": "Junior Accountant",
        "description": "Maintains financial records and assists with accounting activities.",
        "required_skills": "Accounting, Financial Analysis, MS Office"
    },
    {
        "name": "Marketing Executive",
        "description": "Plans and executes marketing activities to promote products and services.",
        "required_skills": "Marketing, Communication, MS Office"
    },
    {
        "name": "Sales Assistant",
        "description": "Assists customers and supports sales activities and operations.",
        "required_skills": "Communication, MS Office"
    },
    {
        "name": "School Counselor",
        "description": "Provides guidance and counseling support to students.",
        "required_skills": "Counseling, Communication"
    },
    {
        "name": "Professor",
        "description": "Teaches students and conducts academic and research activities.",
        "required_skills": "Communication, Research"
    },
    {
        "name": "Research Scientist",
        "description": "Conducts research and develops solutions using scientific and technical methods.",
        "required_skills": "Machine Learning, Data Analysis, Python, Research"
    },
    {
        "name": "Clerk",
        "description": "Performs administrative, record-keeping, and office-related tasks.",
        "required_skills": "MS Office, Communication"
    },
    {
        "name": "Data Entry Operator",
        "description": "Enters, updates, and maintains information in computer systems.",
        "required_skills": "MS Office, Communication"
    }
]


db = SessionLocal()
try:
    for career in careers:
        existing = db.query(CareerDB).filter(
            CareerDB.name == career["name"]
        ).first()

        if existing:
            print(f"Already exists: {career['name']}")
            continue

        db.add(
            CareerDB(
                name=career["name"],
                description=career["description"],
                required_skills=career["required_skills"],
            )
        )
        print(f"Added: {career['name']}")

    db.commit()
    print("\nSeed completed successfully!")
except Exception:
    db.rollback()
    raise
finally:
    db.close()