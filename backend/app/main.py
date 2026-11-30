from __future__ import annotations

import os
import tempfile
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .ml.pipeline import TARGET, dataset_report, normalize_brand, prediction_row, train_model

ROOT = Path(__file__).resolve().parents[1]
DATASET = Path(os.getenv("CAR_DATASET", ROOT / "data" / "Car details v3.csv"))
ARTIFACT = Path(os.getenv("CAR_MODEL", ROOT / "models" / "car_price.joblib"))
UPLOADED_DATASET = Path(os.getenv("CAR_UPLOADED_DATASET", ROOT / "data" / "uploaded_dataset.csv"))

def active_dataset() -> Path:
    return UPLOADED_DATASET if UPLOADED_DATASET.exists() else DATASET
app = FastAPI(title="Used Car Price Intelligence API", version="1.0.0")
logger = logging.getLogger(__name__)
default_frontend_origins = "http://localhost:5173,http://127.0.0.1:5173,https://autovalue-frontend-udpv.onrender.com"
frontend_origins = [origin.strip() for origin in os.getenv("FRONTEND_ORIGINS", default_frontend_origins).split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=frontend_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


class PredictionInput(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    year: int = Field(ge=1980, le=2035)
    km_driven: int = Field(ge=0, le=2_000_000)
    fuel: str
    seller_type: str
    transmission: str
    owner: str
    mileage: str = Field(min_length=1, max_length=50)
    engine: str = Field(min_length=1, max_length=50)
    max_power: str = Field(min_length=1, max_length=50)
    seats: float | None = Field(default=None, ge=1, le=20)


@app.get("/api/health")
def health():
    return {"status": "ok", "dataset_available": DATASET.exists(), "model_available": ARTIFACT.exists()}


@app.get("/api/dataset")
def get_dataset():
    source = active_dataset()
    if not source.exists():
        raise HTTPException(404, "Dataset not found. Place the CSV at backend/data/Car details v3.csv.")
    try:
        return dataset_report(source)
    except Exception:
        raise HTTPException(400, "Dataset could not be read as a valid CSV.")


@app.post("/api/dataset/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Upload a CSV file.")
    content = await file.read(20 * 1024 * 1024 + 1)
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(413, "CSV files must be 20 MB or smaller.")
    destination = UPLOADED_DATASET
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".upload-", suffix=".csv", dir=destination.parent, delete=False) as handle:
            staging = Path(handle.name)
            handle.write(content)
        dataset_report(staging)
        os.replace(staging, destination)
    except Exception as e:
        if staging:
            staging.unlink(missing_ok=True)
        raise HTTPException(400, f"Dataset validation failed: {str(e)}")
    return {"message": "Dataset uploaded and validated.", "dataset": dataset_report(destination)}


@app.post("/api/model/train")
def train():
    source = active_dataset()
    if not source.exists():
        raise HTTPException(404, "No dataset is available.")
    try:
        result = train_model(source, ARTIFACT)
    except Exception as e:
        logger.exception("Model training failed")
        raise HTTPException(400, "Training failed. Check that the dataset has the required columns and valid selling_price values.")
    return {"status": "trained", "metrics": result["metrics"], "train_rows": result["train_rows"], "test_rows": result["test_rows"], "records_used": result["records_used"], "records_removed": result["records_removed"], "removed_reason": result["removed_reason"], "split_method": result["split_method"], "trained_at": datetime.now(timezone.utc).isoformat()}


@app.get("/api/model/insights")
def insights():
    if not ARTIFACT.exists():
        raise HTTPException(503, "Model has not been trained yet.")
    bundle = joblib.load(ARTIFACT)
    prep = bundle["pipeline"].named_steps["preprocess"]
    model = bundle["pipeline"].named_steps["model"]
    names = prep.get_feature_names_out()
    coefs = sorted([{"feature": str(n), "coefficient": float(c)} for n, c in zip(names, model.coef_)], key=lambda x: abs(x["coefficient"]), reverse=True)[:20]
    return {"metrics": bundle["metrics"], "train_rows": bundle["train_rows"], "test_rows": bundle["test_rows"], "records_removed": bundle["records_removed"], "split_method": bundle["split_method"], "coefficients": coefs, "explanation": "Linear Regression coefficients describe conditional associations in this fitted model; they are not causal effects.", "torque_excluded_reason": bundle["torque_excluded_reason"]}


@app.get("/api/analytics/summary")
@app.get("/api/analytics/charts")
def analytics():
    source = active_dataset()
    if not source.exists():
        raise HTTPException(404, "Dataset unavailable.")
    df = pd.read_csv(source)
    price = pd.to_numeric(df[TARGET], errors="coerce")
    result = {"listings": int(len(df)), "mean_price": float(price.mean()), "median_price": float(price.median()), "brands": int(df.name.map(normalize_brand).nunique()), "by_fuel": df.assign(_price=price).groupby("fuel", dropna=True)._price.median().dropna().to_dict(), "by_year": df.assign(_price=price).groupby("year", dropna=True)._price.median().dropna().to_dict()}
    if ARTIFACT.exists():
        result["model_metrics"] = joblib.load(ARTIFACT)["metrics"]
    return result


@app.post("/api/predictions")
def predict(data: PredictionInput):
    if not ARTIFACT.exists():
        raise HTTPException(503, "The model is not trained yet. Train a model from Dataset Management first.")
    try:
        bundle: dict[str, Any] = joblib.load(ARTIFACT)
        row = prediction_row(data.model_dump())
        price = max(0.0, float(bundle["pipeline"].predict(row)[0]))
        return {"selling_price": round(price, 2), "currency": "INR", "input": data.model_dump()}
    except Exception:
        raise HTTPException(422, "Prediction failed. Check the vehicle details and try again.")
