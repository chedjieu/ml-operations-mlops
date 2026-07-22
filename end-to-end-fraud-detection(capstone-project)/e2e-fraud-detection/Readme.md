# E2E Fraud Detection — Streaming → Training → Serving

End-to-end MLOps capstone: stream fake card transactions through Kafka, land them in a CSV, train a logistic regression fraud model on a schedule with Airflow, and serve predictions with BentoML.

## What this project does

This lab connects the skills from the other modules into one pipeline:

| Stage | Tool | Role |
|-------|------|------|
| Ingest | Kafka + Python producer/consumer | Generate and persist transaction events |
| Train | Airflow DAG + scikit-learn | Daily (or manual) `LogisticRegression` training |
| Serve | BentoML | HTTP `/classify` API over transaction amounts |

It is intentionally simplified (single feature: `amount`) so you can focus on **wiring systems together**, not on advanced fraud feature engineering.

## Architecture

```
producer.py                    consumer.py
  Faker transactions  ──►  Kafka topic "transactions"  ──►  data/transactions_log.csv
  (~20% labeled fraud)         localhost:9092

                                      │
                                      ▼
                         Airflow DAG (docker)
                         fraud_detection_model_training
                         schedule: @daily (also trigger manually)
                                      │
                                      ▼
                         models/fraud_model.pkl
                                      │
                         joblib → bentoml.sklearn.save_model("fraud_model")
                                      │
                                      ▼
                         bentoml serve service.py:svc
                         POST /classify  [[amount]] → { "predictions": [0|1] }
```

Docker Compose also runs the supporting infrastructure:

```
zookeeper :2181
kafka     :9092
postgres  :5432   ← Airflow metadata
airflow-webserver :8081  (LocalExecutor, custom image from Dockerfile)
airflow-scheduler
```

## Prerequisites

- Docker Desktop (**4 GB+ RAM** recommended)
- Python 3.10+ on the host
- Free ports: **2181**, **9092**, **5432**, **8081**, **3000**
- Do **not** run `kafka-learn` or `airflow-learn` stacks at the same time (port clashes)

## Project layout

```
e2e-fraud-detection/
├── Readme.md
├── .env                      # AIRFLOW_UID=50000
├── docker-compose.yml        # Kafka + Postgres + Airflow
├── Dockerfile                # apache/airflow:2.8.1 + pip deps
├── requirements.txt          # installed inside the Airflow image
├── producer.py               # → topic "transactions"
├── consumer.py               # → data/transactions_log.csv
├── dags/training_dag.py      # fraud_detection_model_training
├── service.py                # BentoML FraudDetector
├── bentofile.yaml
├── data/transactions_log.csv # sample / accumulated events
└── models/fraud_model.pkl    # written by the DAG
```

## Quick start

### 1. Host Python packages

`requirements.txt` is for the **Airflow container**. On your host machine:

```bash
cd e2e-fraud-detection
python -m venv .venv

# Git Bash:    source .venv/Scripts/activate
# PowerShell:  .\.venv\Scripts\Activate.ps1

pip install kafka-python pandas scikit-learn bentoml faker joblib
```

### 2. Start infrastructure

```bash
# .env should contain: AIRFLOW_UID=50000
docker compose up -d --build
```

Wait until containers are healthy, then open Airflow:

- UI: [http://localhost:8081](http://localhost:8081)
- Login: **admin** / **admin**

### 3. Stream transactions (two terminals)

**Terminal A — producer**

```bash
python producer.py
```

**Terminal B — consumer**

```bash
python consumer.py
```

Let them run until `data/transactions_log.csv` has **at least 10 rows** (a few minutes is fine). Sample rows may already be present in the repo.

Transaction fields: `transaction_id`, `user_id`, `amount`, `timestamp`, `merchant_id`, `is_fraud`.

### 4. Train with Airflow

1. In the UI, find DAG **`fraud_detection_model_training`**
2. Toggle it **on**
3. Trigger a run (play button)
4. Open task logs for `train_fraud_detection_model`

On success, `models/fraud_model.pkl` is written (mounted from the host into `/opt/airflow/models`).

Training logic (simplified):

- Feature: `amount`
- Target: `is_fraud`
- Model: `LogisticRegression`
- Skips if the CSV is missing, empty, or has fewer than 10 rows

### 5. Register the model in BentoML and serve

```bash
python - <<'PY'
import joblib, bentoml
model = joblib.load("models/fraud_model.pkl")
bentoml.sklearn.save_model("fraud_model", model)
print("Saved fraud_model to BentoML store")
PY

bentoml models list
bentoml serve service.py:svc --reload
```

API base: [http://127.0.0.1:3000](http://127.0.0.1:3000)

Optional package build:

```bash
bentoml build .
```

### 6. Test `/classify`

High amount (more likely fraud in this synthetic setup):

```bash
curl -X POST http://127.0.0.1:3000/classify \
  -H "Content-Type: application/json" \
  --data "[[1500.50]]"
```

Low amount:

```bash
curl -X POST http://127.0.0.1:3000/classify \
  -H "Content-Type: application/json" \
  --data "[[25.20]]"
```

Response shape:

```json
{"predictions": [1]}
```

`1` = fraud, `0` = not fraud. Input must be a 2D array of shape `(n, 1)` (amount only).

## API

| Method | Path | Body | Response |
|--------|------|------|----------|
| `POST` | `/classify` | `[[amount], ...]` as JSON (float64) | `{ "predictions": [0\|1, ...] }` |

## Services & ports

| Service | Host port | Notes |
|---------|----------:|-------|
| Zookeeper | 2181 | Confluent 7.3.0 |
| Kafka | 9092 | Topic: `transactions` |
| Postgres | 5432 | Airflow metadata (`airflow`/`airflow`) |
| Airflow UI | 8081 | User **admin** / **admin** |
| BentoML | 3000 | `FraudDetector` service |

## Notes & gotchas

- Always use `docker compose up -d --build` the first time so the custom Airflow image installs pandas / sklearn / joblib.
- Airflow credentials are created in `airflow-init` as **admin/admin** (not `airflow/airflow`).
- The model uses only `amount` — pedagogical, not production-grade fraud detection.
- `logs/` under this folder can create very long Windows paths; they are gitignored — do not commit them.
- Stop with:

```bash
docker compose down
```

## What you should be able to explain after this lab

1. How streaming ingestion feeds offline/batch training  
2. Why Airflow mounts `data/` and `models/` into the container  
3. How a pickle becomes a BentoML model tag and an HTTP API  
4. Where you would next add monitoring, feature stores, or model registry promotion gates  
