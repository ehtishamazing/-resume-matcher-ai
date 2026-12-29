"""Generate synthetic resume-matching data.

The same seed must always produce the same files. That matters because
later matching experiments need a stable dataset to compare against.
"""

from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

# Canonical skill -> messy spellings a real resume might use.
SKILL_ALIASES = {
    "python": ["Python", "python3", "Py"],
    "sql": ["SQL", "sql", "MySQL"],
    "machine learning": ["Machine Learning", "ML", "machine-learning"],
    "data analysis": ["Data Analysis", "data analytics", "EDA"],
    "javascript": ["JavaScript", "JS", "javascript"],
    "react": ["React", "ReactJS", "react.js"],
    "fastapi": ["FastAPI", "fastapi"],
    "docker": ["Docker", "docker"],
    "git": ["Git", "git", "GitHub"],
    "communication": ["Communication", "comms", "communication skills"],
    "excel": ["Excel", "MS Excel", "spreadsheet"],
    "nlp": ["NLP", "natural language processing"],
}

FIRST_NAMES = ["Ali", "Sara", "Ahmed", "Fatima", "Bilal", "Ayesha", "Usman", "Zainab", "Hassan", "Maryam"]
LAST_NAMES = ["Khan", "Ahmed", "Ali", "Malik", "Shah", "Iqbal", "Raza", "Noor", "Aslam", "Tariq"]
CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad", "Multan"]
JOB_TITLES = [
    "ML Intern", "Data Analyst", "Backend Developer", "Frontend Developer",
    "AI Engineer", "Data Scientist", "Full Stack Developer", "BI Analyst",
]
COMPANIES = ["TechNova", "DataWorks", "CloudNine", "FinEdge", "HealthAI", "RetailIQ", "LogiTrack", "EduSpark"]


def messy_skills(rng: random.Random, count: int) -> list[str]:
    canonical = rng.sample(sorted(SKILL_ALIASES), k=min(count, len(SKILL_ALIASES)))
    return [rng.choice(SKILL_ALIASES[skill]) for skill in canonical]


def generate(seed: int = 42) -> dict[str, list[dict]]:
    rng = random.Random(seed)
    start = date(2026, 1, 1)

    candidates = []
    for i in range(1, 301):
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "city": rng.choice(CITIES),
            "years_experience": rng.randint(0, 10),
            "skills": ";".join(messy_skills(rng, rng.randint(3, 7))),
        })

    jobs = []
    for i in range(1, 61):
        jobs.append({
            "job_id": f"J{i:03d}",
            "title": rng.choice(JOB_TITLES),
            "company": rng.choice(COMPANIES),
            "city": rng.choice(CITIES),
            "min_experience": rng.randint(0, 5),
            "required_skills": ";".join(messy_skills(rng, rng.randint(3, 6))),
            "posted_date": (start + timedelta(days=rng.randint(0, 179))).isoformat(),
        })

    outcomes = []
    for i in range(1, 1201):
        candidate = rng.choice(candidates)
        job = rng.choice(jobs)
        # Simple, explainable signal: more shared raw skill text and enough
        # experience makes a positive outcome more likely. Later tasks will
        # replace this rough signal with a proper matching score.
        shared = len(set(candidate["skills"].lower().split(";")) &
                     set(job["required_skills"].lower().split(";")))
        chance = 0.15 + 0.12 * shared
        if candidate["years_experience"] >= job["min_experience"]:
            chance += 0.10
        outcomes.append({
            "application_id": f"A{i:04d}",
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_date": (start + timedelta(days=rng.randint(0, 179))).isoformat(),
            "outcome": "shortlisted" if rng.random() < min(chance, 0.9) else "rejected",
        })

    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main(out_dir: str = "data", seed: int = 42) -> None:
    data = generate(seed)
    out = Path(out_dir)
    for name, rows in data.items():
        write_csv(rows, out / f"{name}.csv")
    print(json.dumps({name: len(rows) for name, rows in data.items()}, indent=2))


if __name__ == "__main__":
    main()
