# RFC-001: Resume–Job Matching Pipeline and Skill List

Status: proposed, Week 1 Task 2. Author: Ehtisham Ul Haq. Dataset from
Task 1: 300 candidates, 60 jobs, 1,200 outcomes, `seed=42`, CPU only,
no paid APIs.

## 1. Problem

Resumes and job posts use different words for the same skill: `JS` /
`JavaScript`, `ML` / `machine-learning` / `Machine Learning`,
`ReactJS` / `react.js`. Exact string matching misses real matches and
rewards spelling luck; keyword counting alone rewards stuffing. The
matcher must normalise skills, score transparently, and explain every
score so a human can audit it.

## 2. Canonical skill list (~120) and aliases

One versioned dictionary maps every alias to one canonical skill, e.g.
`js, javascript -> javascript`; `ml, machine-learning -> machine
learning`; `react.js, reactjs -> react`; `postgres, postgresql ->
postgresql`; `cv, computer-vision -> computer vision`; `py, python3 ->
python`. Adding a skill is one dictionary entry plus one test, no code
change. The v1 list has 120 canonical skills in seven categories:

- **Languages (15):** python, javascript, typescript, java, c, c++,
  c#, go, rust, php, ruby, swift, kotlin, r, sql.
- **ML/AI (20):** machine learning, deep learning, nlp, computer
  vision, neural networks, transformers, llm applications, prompt
  engineering, rag, embeddings, scikit-learn, pytorch, tensorflow,
  keras, xgboost, feature engineering, model evaluation, mlops, data
  augmentation, reinforcement learning.
- **Data (15):** data analysis, pandas, numpy, data visualization,
  statistics, a/b testing, etl, data cleaning, excel, power bi,
  tableau, postgresql, mysql, mongodb, redis.
- **Web (20):** react, angular, vue, next.js, node.js, express,
  fastapi, django, flask, html, css, tailwind css, rest api, graphql,
  websockets, authentication, responsive design, redux, webpack, vite.
- **Cloud/DevOps (15):** docker, kubernetes, aws, azure, gcp, ci/cd,
  github actions, linux, nginx, terraform, firebase, vercel, supabase,
  cloudflare, monitoring.
- **Engineering practice (20):** git, github, testing, pytest, unit
  testing, debugging, agile, scrum, jira, figma, documentation, code
  review, system design, data structures, algorithms, oop, api design,
  database design, security basics, performance optimization.
- **Professional (15):** communication, teamwork, leadership, problem
  solving, presentation, technical writing, project management,
  stakeholder management, mentoring, research, customer support, sales,
  marketing, seo, content writing.

Task 1's generator already seeds 12 of these with messy aliases
(`src/matcher/data_gen.py`); v1 implementation extends that same table
to the full list rather than starting a second one.

## 3. Normalisation

Lowercase, trim, unify hyphens/underscores/spaces, strip surrounding
punctuation, then map through the alias dictionary. Unknown terms pass
through lowercased and are logged for dictionary review, never dropped
silently. Stopwords are removed only for the semantic step, never for
skill extraction, where short tokens like `r` and `c` are real skills.
Ambiguous short tokens (`go`, `c`) require a skills-section or category
context before they count.

## 4. Hybrid scoring (weights sum to 100)

```
score = 50 x keyword + 35 x semantic + 15 x experience/recency
```

- **Keyword / skill overlap (50):** matched canonical skills divided
  by required canonical skills, required skills weighted above
  nice-to-have. Repeated mentions earn no extra credit (anti-stuffing).
- **Semantic similarity (35):** TF-IDF cosine similarity between
  resume text and job description in v1 (free, CPU, deterministic);
  sentence embeddings are the later upgrade if TF-IDF proves too
  literal. This catches experience described without exact keywords.
- **Experience and recency (15):** experience fit (10) is 1.0 when
  candidate years meet the job minimum, else years/minimum; recency
  (5) decays with time since the skill was last used, so a skill used
  last year outranks one unused for five years.

Every result ships with its three parts plus matched and missing
skill lists. Worked example: resume skills `[JS, React.js, ML]`, job
requires `[JavaScript, React, Python]`. Keyword = 2/3 = 0.67 (matched
javascript, react; missing python) contributing 33.3 points. With an
illustrative semantic similarity of 0.60 (21.0 points) and
experience/recency of 0.90 (13.5 points), the total is **67.8/100**,
explained as: "Strong front-end match; Python gap for the ML part of
the role." The semantic figure is illustrative until the scorer is
implemented and measured; the keyword arithmetic is exact.

Ranking is per job, descending score, ties broken by candidate_id so
results are deterministic. Evaluation compares top-ranked candidates
against the 1,200 historical outcomes (shortlisted/rejected) and
inspects failures manually before any ML model is considered: with
synthetic outcomes built from a simple shared-skill signal, a model
would mostly relearn that signal and hide whether normalisation works.
This explainable hybrid is the baseline later models must beat.

## 5. Latency

Target: under 200 ms per resume–job pair after dictionary load. Alias
lookup is a hash map, TF-IDF vectors are precomputed per document and
cached, and scoring is arithmetic. The benchmark script will report
median and p95 over the full 300 x 60 grid, not a single timed run.

## 6. Failure modes

- Alias collisions (`go` the language vs the verb): context/category
  check for short or ambiguous tokens.
- Keyword stuffing: per-skill credit capped at one; semantic score
  does not reward repetition.
- Missing sections: score only what exists and flag low confidence
  instead of inventing data.
- Dictionary drift: new tools appear faster than the list; frequent
  unmatched terms are logged and reviewed into the dictionary.
- Over-literal semantics: TF-IDF misses synonyms the dictionary does
  not know; the alias table and later embeddings are the mitigation.

## 7. Fairness

Name, gender, age, university, and location are not scoring features;
the same rubric applies to every candidate. Matched/missing skill
explanations let a candidate see and challenge a result. Acceptance
test: identical resumes with different names (and cities) must produce
identical scores. Known limitation: the synthetic outcomes carry a
simple signal, so fairness results on this data prove the mechanism,
not real-world fairness.

## 8. Reproducibility and evidence

`seed=42` is fixed. `tests/test_data_gen.py` now includes a SHA-256
hash test proving two generations of all three CSVs are byte-identical
(and identical to the committed files), alongside count, seed,
unique-ID, reference, and alias tests. Expected outputs:
`data/candidates.csv` 301 lines, `data/jobs.csv` 61,
`data/outcomes.csv` 1,201. Quick start: `pip install -r
requirements.txt`, `PYTHONPATH=src python -m matcher.data_gen`,
`python -m pytest -q`.

## 9. Next steps

Implement in order: dictionary + normalisation, hybrid scorer with
explanations, name-swap fairness test, latency benchmark, evaluation
against outcomes. Each step lands with tests before weights are tuned.
