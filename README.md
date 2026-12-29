# resume-matcher-ai

A synthetic-data resume-to-job matching project. CPU only, no paid API keys.

Week 1 generates a stable fake dataset: 300 candidates, 60 job postings,
and 1,200 application outcomes over six months. Skills are deliberately
messy (`ML`, `machine-learning`, `Machine Learning`) because cleaning
those aliases is part of the matching problem.

## Setup (3 steps)

1. Install the test dependency:
   `pip install -r requirements.txt`
2. Generate the data:
   `PYTHONPATH=src python -m matcher.data_gen`
   This writes `data/candidates.csv`, `data/jobs.csv`, and `data/outcomes.csv`.
3. Run the tests:
   `python -m pytest -q`

## Why a seed?

`seed=42` makes every run produce identical data. Without that, I could
not tell whether a later score changed because my matching improved or
because the dataset changed underneath it.
