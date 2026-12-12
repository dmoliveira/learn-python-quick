<p align="center">
  <img src="assets/hero.svg" alt="Learn Python Quick: a path from modern Python to data, models, deep learning, and APIs" width="100%">
</p>

<p align="center">
  <a href="https://github.com/dmoliveira/learn-python-quick/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/dmoliveira/learn-python-quick/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.11, 3.12, and 3.13" src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/License-MIT-22c55e.svg"></a>
  <a href="https://docs.astral.sh/uv/"><img alt="Powered by uv" src="https://img.shields.io/badge/Powered%20by-uv-DE5FE9"></a>
  <a href="https://docs.astral.sh/ruff/"><img alt="Code style: Ruff" src="https://img.shields.io/badge/Code%20style-Ruff-D7FF64"></a>
</p>

<h1 align="center">🐍 Learn modern Python by building useful things</h1>

**Learn Python Quick** is a practical review course for software engineers moving into **Data
Science**, **Machine Learning**, or **AI engineering**. It starts with functions and data structures,
then moves through typed design, NumPy, pandas, model evaluation, XGBoost, PyTorch, embeddings,
recommenders, and FastAPI.

The default path is offline-friendly, CPU-small, and tested. Advanced libraries are optional.
Examples are educational building blocks—not production systems.

## ⚡ Five-minute start

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/getting-started/installation/).
`uv` installs the right Python version and dependencies for you.

```bash
git clone https://github.com/dmoliveira/learn-python-quick.git
cd learn-python-quick
uv sync --dev
uv run lpq roadmap
make check
```

`make check` is your **first green command**. Then try an exercise:

```bash
make exercise ID=easy/01_sales_summary
```

That learner check fails at first by design. Open
[`exercises/easy/01_sales_summary/answer.py`](exercises/easy/01_sales_summary/answer.py), implement the
small function, and run it again. The normal repository CI stays green because starter checks and
learner behavior checks are separate.

> **Want PyTorch, XGBoost, and FastAPI too?** Run `uv sync --dev --all-extras`. See the
> [setup guide](docs/setup.md) for smaller extra-by-extra installs.

## 🗺️ Choose a path

Search the course offline by topic or difficulty. Each result gives the reading path and,
for exercises, the exact command to check your answer from the repository root.

```bash
uv run lpq find pandas missing
uv run lpq find --level easy
uv run lpq find --level hard ranking
```

| Goal | Suggested route | Time |
|---|---|---:|
| **Fast Python review** | Chapter 00 → 01–04 → easy exercises | 5–7 h |
| **Data Scientist** | Chapter 00 → 01–07 → medium exercises | 11–15 h |
| **ML Engineer** | Chapter 00 → 01–12 → hard exercises | 20–28 h |

See the detailed [learning paths and progress checklist](docs/learning-paths.md#my-progress). You can
read in order or jump directly to one topic—the prerequisites at the top of each chapter show what
you need.

### Pick up where you stopped

In the checkout, `progress` shows the first unchecked task, its reading link and the
exercise command when applicable. Use `--path python` for the fast review, `--path data`
for Data Science, or `--path mle` (the default) for the full course.

```bash
uv run lpq progress --path python --list
uv run lpq progress --path data --next 3
uv run lpq find --remaining --level medium
uv run lpq progress --done 00 01
uv run lpq progress --done easy/01_sales_summary
uv run lpq progress --undo 01
```

The first edit copies the course checklist to `docs/my-progress.md`, a local Markdown
file ignored by Git. You can also edit its checkboxes directly. Marking an exercise is a
self-check; use `make exercise` to test your answer.
`--next 3` lists up to three unchecked tasks in path order. `find --remaining`
skips completed chapters and exercises, including boxes you tick by hand.
When editing a specific path, every ID must belong to that path.

### Choose an exercise for today

```bash
uv run lpq practice --minutes 40
uv run lpq practice pandas --level medium --ready
```

`practice` lists unfinished exercises, starting with those whose required chapters
you have checked off. It shows which chapters to read first. `--ready` hides
exercises that still need reading. `--minutes` uses the **upper end** of each
exercise estimate, excluding reading time. The command reads your local checklist
and exercise guides without editing your files or running your answers.

### Plan a few study sessions

```bash
uv run lpq plan --path python --sessions 3
uv run lpq plan --path data --exercises-only --sessions 4
uv run lpq plan --path data --topic pandas missing --sessions 2
uv run lpq plan --path data --exercises-only --topic pandas --with-reading
```

`plan` splits unfinished tasks in course order. Sessions have similar numbers of tasks;
the time each takes can vary. Each session ends with a command to mark it complete.
Use `--topic` to turn `find` results into a plan. All words must match, and tasks
stay in course order. Combine it with `--exercises-only` to focus on practice.
Add `--with-reading` to include the unchecked chapters needed by those exercises,
even when the chapters do not match your search. Each chapter appears only once,
before the first exercise that needs it. Practice times exclude reading.
Run `plan` again after checking off tasks to spread the rest over your remaining sessions.
To save a Markdown snapshot with working links, redirect the output to a file at the
checkout root. The plan itself does not change your checklist.

```bash
uv run lpq plan --path data --sessions 4 > study.md
# Change [ ] to [x] beside the tasks you finish in study.md.
uv run lpq progress --path data --from-plan study.md --dry-run
uv run lpq progress --path data --from-plan study.md
```

`--dry-run` previews changed IDs, the resulting total and your next task without
writing a file. It also works with `--done` and `--undo`.
You can import the same plan again. Only checked links count. An empty box never
reopens earlier work. If a checked link is unknown or outside the selected path,
the command gives its line number and leaves the whole checklist alone.

## 📚 Curriculum

| # | Module | You will practice |
|---:|---|---|
| 00 | [Start here](chapters/00_start_here/README.md) | Environment, imports, tests, and the learning loop |
| 01 | [Python fundamentals](chapters/01_python_fundamentals/README.md) | Values, functions, arguments, control flow, loops, exceptions |
| 02 | [Data structures and iteration](chapters/02_data_structures_and_iteration/README.md) | Lists, dicts, sets, tuples, comprehensions, `collections`, `itertools` |
| 03 | [Types, OOP, and Pydantic](chapters/03_types_oop_and_pydantic/README.md) | Type hints, classes, protocols, composition, runtime validation |
| 04 | [Files, regex, and HTTP](chapters/04_files_regex_and_http/README.md) | `pathlib`, JSONL/CSV, regular expressions, Requests, safe errors |
| 05 | [NumPy and pandas](chapters/05_numpy_and_pandas/README.md) | Arrays, broadcasting, vectorization, joins, groups, missing data |
| 06 | [ML workflows and metrics](chapters/06_ml_workflows_and_metrics/README.md) | Splits, leakage, pipelines, regression/classification evaluation |
| 07 | [Trees and XGBoost](chapters/07_trees_and_xgboost/README.md) | Decision trees, ensembles, gradient boosting, early stopping |
| 08 | [PyTorch and image models](chapters/08_pytorch_and_images/README.md) | Tensors, autograd, MLP training, 8×8 digit classification |
| 09 | [Embeddings and transformers](chapters/09_embeddings_and_transformers/README.md) | Similarity search, attention, transformer building blocks |
| 10 | [Recommenders](chapters/10_recommenders/README.md) | Popularity, collaborative signals, ranking metrics, neural extension |
| 11 | [FastAPI and MLE](chapters/11_fastapi_and_mle/README.md) | Typed contracts, bounded batch serving, in-process API tests |
| 12 | [Performance and quality](chapters/12_performance_and_quality/README.md) | Profiling, vectorization, generators, caching, testing, review |

The curriculum includes 20 core examples, 6 explicit optional examples, and 12 public-contract
exercises. Scripts run outside the repository with direct Python socket connection/datagram paths
blocked; the runner is a test guard, not an operating-system sandbox for child executables.

## 🧩 Exercises that feel like work

Every exercise has prerequisites, an API contract, example input/output, a public test command, and
an explained answer in [`solutions/`](solutions/README.md). Tests are learning feedback, not secret
grading—everything in this public repository is visible.

| Level | Problem | Main skills |
|---|---|---|
| 🟢 Easy | [Summarize café sales](exercises/easy/01_sales_summary/README.md) | Functions, loops, dicts, validation |
| 🟢 Easy | [Triage incident logs](exercises/easy/02_incident_log/README.md) | Regex, parsing, exceptions |
| 🟡 Medium | [Build customer features](exercises/medium/03_customer_features/README.md) | pandas, grouping, data quality |
| 🟡 Medium | [Evaluate a classifier](exercises/medium/04_classification_metrics/README.md) | Metrics, edge cases, interpretation |
| 🔴 Hard | [Train a leakage-safe risk model](exercises/hard/05_risk_pipeline/README.md) | Pipelines, preprocessing, model evaluation |
| 🔴 Hard | [Recommend unseen items](exercises/hard/06_recommender/README.md) | Ranking, deterministic ties, `Precision@K` |
| 🟢 Easy | [Plan job batches](exercises/easy/07_job_batches/README.md) | Validation, normalization, stable batching |
| 🟢 Easy | [Validate a training configuration](exercises/easy/08_training_config/README.md) | Strict Pydantic fields and normalization |
| 🟡 Medium | [Summarize missing values](exercises/medium/09_missing_values/README.md) | pandas schemas, missingness, stable reports |
| 🟡 Medium | [Select a decision threshold](exercises/medium/10_threshold_selection/README.md) | Precision/recall constraints and deterministic ties |
| 🔴 Hard | [Prepare tensor batches](exercises/hard/11_tensor_batches/README.md) | NumPy shapes, aligned shuffling, array ownership |
| 🔴 Hard | [Build a prediction envelope](exercises/hard/12_prediction_envelope/README.md) | Strict response schemas, derived counts, serialization |

Want more after these twelve? The [challenge catalog](docs/exercise-guide.md#challenge-catalog) adds
open-ended XGBoost, image, retrieval, recommender, API, and profiling extensions.

## 📊 Data and evaluation

- Core examples use small datasets packaged by scikit-learn: Breast Cancer Wisconsin, Diabetes,
  Wine, and Digits. They do not download data at runtime.
- Exercise fixtures are generated in this repository and can be recreated exactly.
- The [dataset manifest](datasets/manifest.json) and [dataset guide](docs/datasets.md) record source,
  terms, generation, and network behavior.
- The [metrics guide](docs/metrics.md) explains what to measure for regression, classification,
  images, retrieval, and recommenders—and what each metric can hide.

## 🧱 Repository map

```text
chapters/    short guides + runnable examples
datasets/    generated fixtures + provenance manifest
docs/        setup, paths, metrics, references, and glossary
exercises/   starter code and learner-facing tests
solutions/   working answers with reasoning
src/         reusable, typed course code
tests/       core, solution, docs, and optional integration checks
```

## ✅ Engineering standards

The repository follows public guidance such as [PEP 8](https://peps.python.org/pep-0008/), the
[Python typing specification](https://typing.python.org/), official library documentation, small
reviewable modules, deterministic tests, and explicit API contracts. These practices are common on
large engineering teams. We do **not** claim to reproduce private Google or Meta standards; public
company guides are listed as additional context in [references](docs/references.md).

Run the same gates used by CI:

```bash
make check         # core, offline-default, target under 60 seconds
make wheel-smoke   # clean wheel install + outside-repo execution
make setup-all && make test-optional  # optional tests + examples, target under 3 minutes
```

## 🤝 Contributing

Small fixes, new exercises, accessibility improvements, and clearer explanations are welcome. Read
[`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request. This project uses the
[MIT License](LICENSE) and the [Contributor Covenant](CODE_OF_CONDUCT.md).

<p align="center"><strong>Fork it. Break it. Measure it. Improve it. 🚀</strong></p>
