# MLflow Learn — Experiment Tracking & Model Comparison

Run the MLflow Tracking UI, train three regressors on synthetic data, and compare metrics side by side in a single experiment.

## What this project does

Students practice:

- Starting a local **MLflow Tracking Server / UI**
- Logging **metrics** and **sklearn models** as artifacts
- Comparing **Linear Regression**, **Decision Tree**, and **Random Forest** runs
- Using experiment names and run names to keep results organized

Script: `model-test.py`  
Experiment: **`ML Model Experiment`**  
Tracking URI: `http://127.0.0.1:5000`

## Architecture

```
Terminal 1                         Terminal 2
──────────                         ──────────
mlflow ui (:5000)  ◄────────────  model-test.py
       │                              │
       │                              ├─ make_regression (100×4)
       │                              ├─ train / predict each model
       │                              ├─ log_metric: mse, rmse, mae, r2, explained_variance
       │                              └─ mlflow.sklearn.log_model(...)
       ▼
  UI: Experiments → "ML Model Experiment"
  Local store: ./mlruns  +  ./mlartifacts
```

## Prerequisites

- Python 3.10+
- Free port **5000**
- No Docker required

## Project layout

```
mlflow-learn/
├── Readme.md
├── model-test.py       # trains 3 models and logs to MLflow
├── mlruns/             # created at runtime (gitignored)
└── mlartifacts/        # created at runtime (gitignored)
```

## Quick start

### 1. Install dependencies

```bash
cd mlflow-learn
python -m venv .venv

# Git Bash:    source .venv/Scripts/activate
# PowerShell:  .\.venv\Scripts\Activate.ps1

pip install mlflow scikit-learn numpy
```

### 2. Start the MLflow UI (terminal 1)

```bash
mlflow ui
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000)

The training script **requires** this server — it calls `mlflow.set_tracking_uri("http://127.0.0.1:5000")`.

### 3. Run the experiment (terminal 2)

```bash
python model-test.py
```

You should see printed metrics for each model, then:

```text
Experiment completed! Check the MLflow server for details.
```

### 4. Compare runs in the UI

1. Open experiment **ML Model Experiment**
2. Select the three runs:
   - `Linear Regression`
   - `Decision Tree Regressor`
   - `Random Forest Regressor`
3. Compare **mse**, **rmse**, **mae**, **r2**, **explained_variance**
4. Inspect logged model artifacts under each run

## Experiment details

| Item | Value |
|------|-------|
| Dataset | `make_regression(n_samples=100, n_features=4, noise=0.1, random_state=42)` |
| Split | 80 / 20, `random_state=42` |
| Models | `LinearRegression`, `DecisionTreeRegressor`, `RandomForestRegressor` |
| Metrics | `mse`, `rmse`, `mae`, `r2`, `explained_variance` |

## Notes & gotchas

- Start **`mlflow ui` before** `python model-test.py`, or the tracking URI call will fail.
- `mlruns/` and `mlartifacts/` grow with every run and are gitignored — safe to delete locally to reset.
- This lab uses a local file-backed store via the UI process; no remote MLflow server is required.

## What you should be able to explain after this lab

1. Why experiment tracking matters for reproducible ML  
2. Difference between logging a metric and logging a model artifact  
3. How to pick a “best” model from the UI comparison view  
4. How tracking complements later serving (BentoML) and orchestration (Airflow)  
