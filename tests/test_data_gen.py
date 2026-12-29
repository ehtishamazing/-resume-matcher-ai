import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from matcher.data_gen import generate


def test_counts():
    data = generate(seed=42)
    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["outcomes"]) == 1200


def test_same_seed_same_data():
    assert generate(seed=42) == generate(seed=42)


def test_different_seed_differs():
    assert generate(seed=42) != generate(seed=7)


def test_ids_unique_and_references_valid():
    data = generate(seed=42)
    candidate_ids = {c["candidate_id"] for c in data["candidates"]}
    job_ids = {j["job_id"] for j in data["jobs"]}
    assert len(candidate_ids) == 300
    assert len(job_ids) == 60
    for outcome in data["outcomes"]:
        assert outcome["candidate_id"] in candidate_ids
        assert outcome["job_id"] in job_ids
        assert outcome["outcome"] in {"shortlisted", "rejected"}


def test_messy_aliases_present():
    data = generate(seed=42)
    all_skills = ";".join(c["skills"] for c in data["candidates"])
    # At least one alias spelling should appear, not only canonical names.
    assert any(alias in all_skills for alias in ["ML", "JS", "Py", "MySQL", "ReactJS"])
