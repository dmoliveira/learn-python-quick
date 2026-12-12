# Learning paths

Pick the smallest path that reaches your goal. Every path starts with the 15-minute orientation in
Chapter 00. Times are rough estimates and include orientation plus exercises.

## ⚡ Fast Python review (5–7 hours)

For engineers who already use another programming language.

1. [Start here](../chapters/00_start_here/README.md): run one example and learn the test loop.
2. [Python fundamentals](../chapters/01_python_fundamentals/README.md)
3. [Data structures and iteration](../chapters/02_data_structures_and_iteration/README.md)
4. [Types, OOP, and Pydantic](../chapters/03_types_oop_and_pydantic/README.md)
5. [Files, regex, and HTTP](../chapters/04_files_regex_and_http/README.md)
6. Solve all four [easy exercises](../exercises/easy/README.md).

**Done means:** you can design a small typed module, parse imperfect input, handle expected errors,
and test the public contract.

## 📊 Data Scientist (11–15 hours)

1. Start with [Chapter 00](../chapters/00_start_here/README.md).
2. Complete the remaining fast review steps above, then:

   1. [NumPy and pandas](../chapters/05_numpy_and_pandas/README.md)
   2. [ML workflows and metrics](../chapters/06_ml_workflows_and_metrics/README.md)
   3. [Trees and XGBoost](../chapters/07_trees_and_xgboost/README.md)
   4. Solve all four [medium exercises](../exercises/medium/README.md).
   5. Read the [metrics field guide](metrics.md).

**Done means:** you can build a leakage-safe tabular pipeline, choose a useful metric, compare a
baseline with a stronger model, and explain uncertainty and failure cases.

## 🛠️ Machine Learning Engineer (20–28 hours)

1. Start with [Chapter 00](../chapters/00_start_here/README.md).
2. Complete the remaining Data Scientist path, then:

   1. [PyTorch and image models](../chapters/08_pytorch_and_images/README.md)
   2. [Embeddings and transformers](../chapters/09_embeddings_and_transformers/README.md)
   3. [Recommenders](../chapters/10_recommenders/README.md)
   4. [FastAPI and MLE](../chapters/11_fastapi_and_mle/README.md)
   5. [Performance and quality](../chapters/12_performance_and_quality/README.md)
   6. Solve all four [hard exercises](../exercises/hard/README.md).

**Done means:** you can train and evaluate a small model, expose typed single/batch prediction
boundaries, reason about ranking and embeddings, and identify what an educational service still
needs for production.

## My progress

Tick the boxes with `[x]`, or use `uv run lpq progress --list` from the checkout.
`uv run lpq progress --done 00` creates your own `docs/my-progress.md` on the first edit.
The CLI then uses that copy, including any boxes you tick by hand. Git ignores it.

### Modern Python foundation

- [ ] [00 · Start here](../chapters/00_start_here/README.md)
- [ ] [01 · Python fundamentals](../chapters/01_python_fundamentals/README.md)
- [ ] [02 · Data structures and iteration](../chapters/02_data_structures_and_iteration/README.md)
- [ ] [03 · Types, OOP, and Pydantic](../chapters/03_types_oop_and_pydantic/README.md)
- [ ] [04 · Files, regex, and HTTP](../chapters/04_files_regex_and_http/README.md)
- [ ] [Easy · Summarize café sales](../exercises/easy/01_sales_summary/README.md)
- [ ] [Easy · Triage incident logs](../exercises/easy/02_incident_log/README.md)
- [ ] [Easy · Plan job batches](../exercises/easy/07_job_batches/README.md)
- [ ] [Easy · Validate a training configuration](../exercises/easy/08_training_config/README.md)

### Data Science

- [ ] [05 · NumPy and pandas](../chapters/05_numpy_and_pandas/README.md)
- [ ] [06 · ML workflows and metrics](../chapters/06_ml_workflows_and_metrics/README.md)
- [ ] [07 · Trees and XGBoost](../chapters/07_trees_and_xgboost/README.md)
- [ ] [Medium · Build customer features](../exercises/medium/03_customer_features/README.md)
- [ ] [Medium · Evaluate a classifier](../exercises/medium/04_classification_metrics/README.md)
- [ ] [Medium · Summarize missing values](../exercises/medium/09_missing_values/README.md)
- [ ] [Medium · Select a decision threshold](../exercises/medium/10_threshold_selection/README.md)
- [ ] [Read the metrics field guide](metrics.md)

### Machine Learning Engineering

- [ ] [08 · PyTorch and image models](../chapters/08_pytorch_and_images/README.md)
- [ ] [09 · Embeddings and transformers](../chapters/09_embeddings_and_transformers/README.md)
- [ ] [10 · Recommenders](../chapters/10_recommenders/README.md)
- [ ] [11 · FastAPI and MLE](../chapters/11_fastapi_and_mle/README.md)
- [ ] [12 · Performance and quality](../chapters/12_performance_and_quality/README.md)
- [ ] [Hard · Train a leakage-safe risk model](../exercises/hard/05_risk_pipeline/README.md)
- [ ] [Hard · Recommend unseen items](../exercises/hard/06_recommender/README.md)
- [ ] [Hard · Prepare tensor batches](../exercises/hard/11_tensor_batches/README.md)
- [ ] [Hard · Build a prediction envelope](../exercises/hard/12_prediction_envelope/README.md)

## Retention plan

Revisit one solved exercise after 1 day, 1 week, and 1 month. Delete your answer before each retry.
Change one requirement—for example, missing input or imbalanced labels—to test understanding rather
than memory.
