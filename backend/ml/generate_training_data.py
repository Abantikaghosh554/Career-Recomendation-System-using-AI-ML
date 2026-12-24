from pathlib import Path
import sys
import numpy as np
import pandas as pd

ML_DIR = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from schema import (  # noqa: E402
    CAREER_CLASSES,
    DATA_PATH,
    GENERAL_SKILL_COLUMNS,
    TARGET_COLUMN,
    TECH_SKILL_COLUMNS,
)

SAMPLES_PER_CAREER = 600
LABEL_NOISE_RATE = 0.06
RANDOM_SEED = 42

# Skill probability archetypes mirror the 7 live tech roles plus realistic overlap.
# choice_groups pick 1 (occasionally 2) interchangeable skills, e.g. Java / C++ / C.
ARCHETYPES = {
    "Software Engineer": {
        "choice_groups": [(["java_skill", "cpp_skill", "c_skill"], 0.95)],
        "core": {"web_development_skill": 0.80, "dsa_skill": 0.85, "git_github_skill": 0.65},
        "secondary": {
            "sql_skill": 0.45,
            "python_skill": 0.40,
            "cloud_computing_skill": 0.25,
            "devops_skill": 0.20,
            "database_management_skill": 0.20,
        },
        "general_means": {"problem_solving": 7.5, "analytical_thinking": 6.5, "logical_reasoning": 7.5, "communication": 6.5},
        "confusers": ["ML Engineer", "Cloud Engineer", "Database Administrator"],
    },
    "Data Analyst": {
        "choice_groups": [(["power_bi_skill", "tableau_skill"], 0.85)],
        "core": {
            "sql_skill": 0.90,
            "data_analysis_skill": 0.90,
            "ms_excel_skill": 0.80,
            "data_visualization_skill": 0.70,
            "statistics_skill": 0.65,
        },
        "secondary": {
            "python_skill": 0.45,
            "database_management_skill": 0.30,
            "power_bi_skill": 0.25,
            "tableau_skill": 0.25,
        },
        "general_means": {"problem_solving": 6.5, "analytical_thinking": 7.8, "logical_reasoning": 6.5, "communication": 7.2},
        "confusers": ["Data Scientist", "Database Administrator"],
    },
    "Data Scientist": {
        "choice_groups": [],
        "core": {
            "python_skill": 0.90,
            "data_analysis_skill": 0.85,
            "machine_learning_skill": 0.85,
            "statistics_skill": 0.80,
        },
        "secondary": {
            "sql_skill": 0.55,
            "data_visualization_skill": 0.45,
            "power_bi_skill": 0.20,
            "tableau_skill": 0.15,
            "dsa_skill": 0.25,
            "git_github_skill": 0.30,
        },
        "general_means": {"problem_solving": 7.5, "analytical_thinking": 8.0, "logical_reasoning": 7.0, "communication": 6.8},
        "confusers": ["ML Engineer", "Data Analyst"],
    },
    "ML Engineer": {
        "choice_groups": [(["cpp_skill", "java_skill"], 0.20)],
        "core": {
            "python_skill": 0.92,
            "machine_learning_skill": 0.92,
            "dsa_skill": 0.72,
            "git_github_skill": 0.65,
        },
        "secondary": {
            "statistics_skill": 0.55,
            "data_analysis_skill": 0.45,
            "cloud_computing_skill": 0.35,
            "devops_skill": 0.30,
            "sql_skill": 0.30,
        },
        "general_means": {"problem_solving": 7.8, "analytical_thinking": 7.2, "logical_reasoning": 7.6, "communication": 6.3},
        "confusers": ["Data Scientist", "Software Engineer", "Cloud Engineer"],
    },
    "Database Administrator": {
        "choice_groups": [(["java_skill", "python_skill"], 0.20)],
        "core": {"sql_skill": 0.95, "database_management_skill": 0.95},
        "secondary": {
            "data_analysis_skill": 0.40,
            "cloud_computing_skill": 0.35,
            "networking_cybersecurity_skill": 0.35,
            "devops_skill": 0.25,
            "ms_excel_skill": 0.25,
            "git_github_skill": 0.20,
        },
        "general_means": {"problem_solving": 6.8, "analytical_thinking": 7.0, "logical_reasoning": 7.5, "communication": 6.5},
        "confusers": ["Data Analyst", "Cloud Engineer", "Cybersecurity Analyst"],
    },
    "Cloud Engineer": {
        "choice_groups": [(["python_skill", "java_skill", "c_skill"], 0.25)],
        "core": {
            "cloud_computing_skill": 0.92,
            "devops_skill": 0.90,
            "networking_cybersecurity_skill": 0.58,
            "git_github_skill": 0.65,
        },
        "secondary": {
            "database_management_skill": 0.30,
            "sql_skill": 0.25,
            "web_development_skill": 0.25,
            "dsa_skill": 0.20,
        },
        "general_means": {"problem_solving": 7.5, "analytical_thinking": 6.5, "logical_reasoning": 7.0, "communication": 6.8},
        "confusers": ["Cybersecurity Analyst", "Software Engineer", "Database Administrator"],
    },
    "Cybersecurity Analyst": {
        "choice_groups": [(["python_skill", "c_skill", "cpp_skill"], 0.35)],
        "core": {"networking_cybersecurity_skill": 0.96, "cloud_computing_skill": 0.38},
        "secondary": {
            "devops_skill": 0.32,
            "database_management_skill": 0.28,
            "sql_skill": 0.22,
            "git_github_skill": 0.20,
            "web_development_skill": 0.18,
        },
        "general_means": {"problem_solving": 7.8, "analytical_thinking": 7.2, "logical_reasoning": 8.0, "communication": 6.8},
        "confusers": ["Cloud Engineer", "Database Administrator"],
    },
}


def generate_dataset(
    samples_per_career: int = SAMPLES_PER_CAREER,
    label_noise_rate: float = LABEL_NOISE_RATE,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []

    for career in CAREER_CLASSES:
        spec = ARCHETYPES[career]
        for _ in range(samples_per_career):
            tech = {col: 0 for col in TECH_SKILL_COLUMNS}

            for group, prob in spec["choice_groups"]:
                if rng.random() < prob:
                    chosen = str(rng.choice(group))
                    tech[chosen] = int(np.clip(np.round(rng.normal(7.4, 1.8)), 3, 10))
                    if len(group) > 1 and rng.random() < 0.25:
                        other = str(rng.choice([g for g in group if g != chosen]))
                        tech[other] = int(np.clip(np.round(rng.normal(5.8, 1.9)), 2, 10))

            for skill, prob in spec["core"].items():
                if rng.random() < prob:
                    val = int(np.clip(np.round(rng.normal(7.3, 1.8)), 3, 10))
                    tech[skill] = max(tech[skill], val)

            for skill, prob in spec["secondary"].items():
                if tech[skill] == 0 and rng.random() < prob:
                    tech[skill] = int(np.clip(np.round(rng.normal(5.5, 2.0)), 2, 9))

            unused = [c for c in TECH_SKILL_COLUMNS if tech[c] == 0]
            n_dist = int(rng.choice([0, 1, 2], p=[0.50, 0.35, 0.15]))
            if n_dist > 0 and len(unused) >= n_dist:
                for d in rng.choice(unused, size=n_dist, replace=False):
                    tech[str(d)] = int(rng.integers(2, 8))

            # Match StudentForm 3-7 tech skill sparsity (15% denser 8-10 for API robustness)
            cap = int(rng.integers(8, 11)) if rng.random() < 0.15 else 7
            nonzero = [c for c, v in tech.items() if v > 0]
            if len(nonzero) > cap:
                nonzero_sorted = sorted(nonzero, key=lambda c: tech[c] + rng.normal(0, 1.2))
                for drop_col in nonzero_sorted[: len(nonzero) - cap]:
                    tech[drop_col] = 0

            while sum(1 for v in tech.values() if v > 0) < 3:
                fallback_pool = list(spec["core"].keys()) + [
                    g for grp, _ in spec["choice_groups"] for g in grp
                ]
                pick = str(rng.choice(fallback_pool if fallback_pool else TECH_SKILL_COLUMNS))
                if tech[pick] == 0:
                    tech[pick] = int(np.clip(np.round(rng.normal(6.8, 1.9)), 3, 10))

            gen = {}
            n_gen_missing = int(rng.choice([0, 1, 2], p=[0.70, 0.20, 0.10]))
            missing_gen = (
                set(str(x) for x in rng.choice(GENERAL_SKILL_COLUMNS, size=n_gen_missing, replace=False))
                if n_gen_missing
                else set()
            )
            for gcol in GENERAL_SKILL_COLUMNS:
                if gcol in missing_gen:
                    gen[gcol] = 0
                else:
                    gen[gcol] = int(np.clip(np.round(rng.normal(spec["general_means"][gcol], 1.9)), 2, 10))

            # Broadly overlapping CGPA so the model cannot memorize CGPA shortcuts
            cgpa = round(float(np.clip(rng.normal(7.6, 0.9), 5.5, 10.0)), 2)

            target = career
            if rng.random() < label_noise_rate:
                target = str(rng.choice(spec["confusers"]))

            rows.append({"cgpa": cgpa, **tech, **gen, TARGET_COLUMN: target})

    return pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)


def main():
    df = generate_dataset()
    df.to_csv(DATA_PATH, index=False)

    print(f"Saved dataset to: {DATA_PATH}")
    print(f"Shape: {df.shape} | Exact duplicate rows: {df.duplicated().sum()}")
    print("\nClass distribution:")
    print(df[TARGET_COLUMN].value_counts().sort_index().to_string())
    print("\nNon-zero technical skills per row:")
    print((df[TECH_SKILL_COLUMNS] > 0).sum(axis=1).describe().round(2).to_string())


if __name__ == "__main__":
    main()
