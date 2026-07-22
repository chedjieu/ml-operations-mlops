# MLOps Codes — Lecture Labs

Hands-on modules for building production-minded ML systems: experiment tracking, model serving, streaming data, workflow orchestration, and a full end-to-end fraud pipeline.

Each folder is a self-contained lab. Work through them in order if you are new to MLOps; jump to any module if you already know the basics.

## Learning path

| Order | Module | What you learn |
|------:|--------|----------------|
| 1 | [mlflow-learn](mlflow-learn/) | Track experiments, metrics, and model artifacts with MLflow |
| 2 | [bentoml](bentoml/) | Train a model and serve it as a JSON prediction API |
| 3 | [kafka-learn](kafka-learn/) | Produce and consume streaming messages with Apache Kafka |
| 4 | [airflow-learn](airflow-learn/) | Orchestrate multi-step workflows with Apache Airflow |
| 5 | [end-to-end-capstone/e2e-fraud-detection](end-to-end-capstone/e2e-fraud-detection/) | Connect Kafka + Airflow + sklearn + BentoML into one pipeline |

## How the pieces fit together

```
mlflow-learn     →  experiment tracking & model comparison
bentoml          →  package & serve a trained model as an API
kafka-learn      →  stream events (transactions, sensor readings, …)
airflow-learn    →  schedule & orchestrate training / ETL jobs
        │
        ▼
e2e-fraud-detection
  Producer → Kafka → Consumer → CSV
                              → Airflow trains LogisticRegression
                              → BentoML serves /classify
```

The capstone is the integration lab: streaming data feeds a scheduled training job, which produces a model served over HTTP.

## Prerequisites (all labs)

- **Python 3.10+** (3.11 recommended)
- **Docker Desktop** (required for Kafka, Airflow, and the capstone)
- **pip** / venv for local Python packages
- Enough free RAM for Docker (Airflow stacks need roughly **4 GB+**)

Useful host ports used across labs (avoid running conflicting stacks at once):

| Port | Used by |
|-----:|---------|
| 3000 | BentoML serve |
| 5000 | MLflow UI |
| 8081 | Airflow web UI |
| 9092 | Kafka |
| 2181 | Zookeeper |
| 5432 | Postgres (Airflow) |

## Repository layout

```
MLOps-Codes/
├── Readme.md                          ← you are here
├── .gitignore
├── mlflow-learn/                      # Experiment tracking
├── bentoml/                           # Model serving
├── kafka-learn/                       # Streaming basics
├── airflow-learn/                     # Workflow orchestration
└── end-to-end-capstone/
    └── e2e-fraud-detection/           # Full pipeline capstone
```

## Quick start per module

Open the module folder and follow its `Readme.md`. Short pointers:

```bash
# 1) MLflow
cd mlflow-learn
pip install mlflow scikit-learn numpy
mlflow ui                    # http://127.0.0.1:5000
python model-test.py         # other terminal

# 2) BentoML
cd bentoml
pip install "bentoml>=1.1.7,<1.4.0" scikit-learn pandas
python model_train_v1.py
bentoml serve model_service_v1:svc

# 3) Kafka
cd kafka-learn
docker compose up -d
pip install kafka-python
python produce.py            # terminal 1
python consume.py            # terminal 2

# 4) Airflow (IoT DAG)
cd airflow-learn/example-orchestration
docker compose up airflow-init && docker compose up -d
# copy ../iot-dag.py into dags/, then open http://localhost:8081

# 5) Capstone
cd end-to-end-capstone/e2e-fraud-detection
# see that folder's Readme.md for the full runbook
```

## Conventions

- Generated runtime data (`logs/`, `mlruns/`, `mlartifacts/`, `__pycache__/`) is gitignored — do not commit them.
- Prefer one Docker stack at a time on shared ports (Kafka / Airflow / Postgres).
- Module docs use `Readme.md` at each folder root.

## What “done” looks like

After completing all labs you can:

1. Compare models in MLflow and pick a winner by metrics  
2. Serve a sklearn model behind a BentoML HTTP API  
3. Stream JSON events through Kafka topics  
4. Schedule a multi-task Airflow DAG  
5. Run a fraud pipeline from live transactions → trained model → live classification API  
