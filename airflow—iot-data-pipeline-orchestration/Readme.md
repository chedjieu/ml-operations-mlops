# Airflow Learn — IoT Data Pipeline Orchestration

Run Apache Airflow in Docker and schedule a simple IoT workflow: generate binary sensor readings, aggregate counts with XCom, and prepare an email summary.

## What this project does

Students practice:

- Standing up Airflow with **Docker Compose** (CeleryExecutor)
- Writing a **DAG** with Python and Email operators
- Passing data between tasks with **XCom**
- Triggering and inspecting runs in the Airflow UI

The demo DAG (`iot_data_pipeline`) simulates 60 one-second sensor readings (0/1), counts how many of each value appeared, and attempts to email the result to a technician.

## Architecture

```
Docker Compose (example-orchestration/)
┌─────────────────────────────────────────────────────────┐
│  postgres:13  ──┐                                       │
│  redis:7.2    ──┼──► airflow-init                       │
│                 ├──► webserver  (:8081 → 8080)          │
│                 ├──► scheduler                          │
│                 ├──► worker (Celery)                    │
│                 └──► triggerer                          │
│                                                         │
│  Mounted folders: ./dags  ./logs  ./plugins  ./config   │
└─────────────────────────────────────────────────────────┘

DAG: iot_data_pipeline (manual trigger)
  start_task
      → getting_iot_data          # 60 random 0/1 readings
      → aggregate_machine_data    # count_0 / count_1 via XCom
      → send_email                # EmailOperator
      → end_task
```

Optional: Celery **Flower** on port `5555` (`docker compose --profile flower up`).

## Prerequisites

- Docker Desktop (about **4 GB RAM** / 2 CPUs recommended)
- Free host port **8081** (and Redis **6379** if exposed)
- SMTP configured in Airflow only if you want real email delivery (optional for the lab)

## Project layout

```
airflow-learn/
├── Readme.md
├── iot-dag.py                         # DAG source (copy into dags/)
└── example-orchestration/
    ├── docker-compose.yaml            # Airflow 2.10.2 Celery stack
    ├── .env                           # AIRFLOW_UID=...
    ├── dags/                          # ← put the DAG here
    ├── logs/
    ├── plugins/
    └── config/
```

## Quick start

### 1. Start Airflow

```bash
cd example-orchestration

# Ensure mounted folders exist
mkdir -p dags logs plugins config

# Initialize the metadata DB / create default user (first time)
docker compose up airflow-init

# Start the stack
docker compose up -d
```

UI: [http://localhost:8081](http://localhost:8081)  
Default login: **airflow** / **airflow**

### 2. Install the IoT DAG

Airflow only loads files under the mounted `dags/` folder. Copy the lab DAG in:

```bash
# from example-orchestration/
cp ../iot-dag.py dags/iot_dag.py
```

Wait a few seconds for the scheduler to pick it up. In the UI you should see **`iot_data_pipeline`**.

### 3. Run the DAG

1. Toggle the DAG **on**
2. Click **Trigger DAG** (play button)
3. Open **Graph** or **Grid** and inspect task logs

`getting_iot_data` sleeps ~60 seconds by design (one reading per second).

### 4. Stop the stack

```bash
docker compose down
```

## DAG details

| Item | Value |
|------|-------|
| `dag_id` | `iot_data_pipeline` |
| Schedule | `None` (manual only) |
| Catchup | `False` |
| Key callables | `generate_iot_data`, `aggregate_machine_data`, `create_email_content` |

XCom flow:

1. `getting_iot_data` returns a list of 60 bits  
2. `aggregate_machine_data` pulls that list and returns `{count_0, count_1}`  
3. Email task is meant to summarize those counts  

## Notes & gotchas

- **Port remap:** the webserver is published as **8081→8080** so it does not clash with other local services on 8080.
- **EmailOperator caveat:** the current `html_content=create_email_content()` call runs at DAG parse time (no XCom context). For a production-ready email body, switch to Jinja templates or a `PythonOperator` that builds the HTML and passes it forward. The aggregation + XCom path is still the main learning goal.
- **Do not run** this stack at the same time as `e2e-fraud-detection` if both claim port **8081**.
- Runtime `logs/` are large and gitignored — safe to delete locally.

## What you should be able to explain after this lab

1. What the scheduler, webserver, and worker each do  
2. How task dependencies (`>>`) define the graph  
3. How XCom moves small results between tasks  
4. Why DAGs must live under the mounted `dags/` directory  
