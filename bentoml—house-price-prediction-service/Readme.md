# BentoML — House Price Prediction Service

Train a small sklearn regressor on synthetic house data, save it into the BentoML model store, and serve a JSON `/predict` API.

## What this project does

Students practice:

- Training a **LinearRegression** model with scikit-learn
- Saving the model into the **BentoML local store** (`house_price_model`)
- Defining a **BentoML Service** with a typed JSON endpoint
- Calling the live prediction API with `curl`

This is a teaching model (10 synthetic rows). Focus on the **train → store → serve** loop, not model accuracy.

## Architecture

```
model_train_v1.py
  synthetic DataFrame (square_footage, num_rooms → price)
      → LinearRegression.fit(...)
      → bentoml.sklearn.save_model("house_price_model", model)
                │
                ▼
         BentoML model store
         tag: house_price_model:latest
                │
                ▼
model_service_v1.py  (svc = house_price_predictor)
      runner ← house_price_model:latest
      API POST /predict  { square_footage, num_rooms } → { price }
                │
                ▼
         bentoml serve  →  http://127.0.0.1:3000
```

## Prerequisites

- Python 3.10+
- No Docker required for this lab

## Project layout

```
bentoml/
├── Readme.md
├── model_train_v1.py      # train + save to BentoML store
└── model_service_v1.py    # Service + /predict endpoint
```

## Quick start

### 1. Create an environment and install deps

```bash
cd bentoml
python -m venv .venv

# Git Bash:    source .venv/Scripts/activate
# PowerShell:  .\.venv\Scripts\Activate.ps1

pip install "bentoml>=1.1.7,<1.4.0" scikit-learn pandas
```

### 2. Train and register the model

```bash
python model_train_v1.py
```

This must succeed before serving. Confirm the model exists:

```bash
bentoml models list
# expect: house_price_model
```

### 3. Serve the API

```bash
bentoml serve model_service_v1:svc
```

Default URL: [http://127.0.0.1:3000](http://127.0.0.1:3000)

### 4. Call `/predict`

```bash
curl -X POST http://127.0.0.1:3000/predict \
  -H "Content-Type: application/json" \
  -d "{\"square_footage\": 2000, \"num_rooms\": 5}"
```

Example response shape:

```json
{"price": 310000.0}
```

## API

| Method | Path | Body | Response |
|--------|------|------|----------|
| `POST` | `/predict` | `{ "square_footage": float, "num_rooms": int }` | `{ "price": float }` |

Input is validated with Pydantic (`HouseInput`).

## Training details

| Item | Value |
|------|-------|
| Features | `square_footage`, `num_rooms` |
| Target | `price` |
| Model | `sklearn.linear_model.LinearRegression` |
| Split | `train_test_split(..., test_size=0.2, random_state=42)` |
| Saved tag | `house_price_model` (use `:latest` in the service) |

## Notes & gotchas

- **Train before serve.** If `house_price_model` is missing, the service fails at import/load time.
- Pin BentoML to the range above; the service uses the classic `bentoml.Service` + runners API.
- Dataset size is intentionally tiny — fine for the lab, not for real pricing.

## What you should be able to explain after this lab

1. Difference between a pickle file and a BentoML model tag  
2. How a Service loads a runner from the model store  
3. How to expose a typed JSON prediction endpoint  
4. How this pattern reappears in the fraud-detection capstone  
