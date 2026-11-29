"""Dataset parsing and leakage-safe training pipeline for the car dataset."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "selling_price"
REQUIRED = ["name", "year", TARGET, "km_driven", "fuel", "seller_type", "transmission", "owner", "mileage", "engine", "max_power", "torque", "seats"]
NUMERIC = ["year", "km_driven", "mileage_value", "engine_cc", "max_power_bhp", "seats"]
CATEGORICAL = ["brand", "model_family", "fuel", "seller_type", "transmission", "owner", "mileage_unit"]
FEATURES = NUMERIC + CATEGORICAL


def _first_number(value: Any) -> float:
    if pd.isna(value):
        return np.nan
    match = re.search(r"[-+]?(?:\d[\d,]*\.?\d*|\.\d+)", str(value))
    if not match:
        return np.nan
    try:
        return float(match.group().replace(",", ""))
    except ValueError:
        return np.nan


def _mileage(value: Any) -> tuple[float, str]:
    if pd.isna(value) or not str(value).strip():
        return np.nan, "Unknown"
    text = str(value).lower()
    amount = _first_number(text)
    unit = "km/kg" if "km/kg" in text else ("kmpl" if "kmpl" in text else "Unknown")
    return amount, unit


def normalize_brand(name: Any) -> str:
    if pd.isna(name) or not str(name).strip():
        return "Unknown"
    text = re.sub(r"\s+", " ", str(name).strip())
    # Keep manufacturer names that are multi-token in this source intact.
    aliases = [("Land Rover", "Land Rover"), ("Force Gurkha", "Force"), ("Maruti Suzuki", "Maruti"), ("Ashok Leyland", "Ashok Leyland"), ("Mahindra Renault", "Mahindra")]
    for prefix, brand in aliases:
        if text.lower().startswith(prefix.lower()):
            return brand
    return text.split(" ", 1)[0].title()


def model_family(name: Any) -> str:
    """Extract a coarse model family from a listing name, omitting later trim/spec tokens."""
    if pd.isna(name) or not str(name).strip():
        return "Unknown"
    text = re.sub(r"\s+", " ", str(name).strip())
    multiword = ["land rover", "ashok leyland", "maruti suzuki", "mahindra renault", "force gurkha"]
    tokens = text.split()
    count = 2 if text.lower().startswith(tuple(multiword)) else 1
    family = tokens[count:count + 2]
    return " ".join(family).title() if family else "Unknown"


def prepare_frame(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")
    out = frame[REQUIRED].copy()
    for col in ["year", "km_driven", "seats", TARGET]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    mileage = out["mileage"].map(_mileage)
    out["mileage_value"] = mileage.map(lambda v: v[0])
    out["mileage_unit"] = mileage.map(lambda v: v[1])
    out["engine_cc"] = out["engine"].map(_first_number)
    out["max_power_bhp"] = out["max_power"].map(_first_number)
    out["brand"] = out["name"].map(normalize_brand)
    out["model_family"] = out["name"].map(model_family)
    # Torque intentionally excluded: source mixes Nm/kgm and heterogeneous layouts;
    # converting safely would require validated torque and RPM parsers.
    return out


def build_pipeline() -> Pipeline:
    numeric = Pipeline([("imputer", SimpleImputer(strategy="median", add_indicator=True)), ("scale", StandardScaler())])
    categorical = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))])
    prep = ColumnTransformer([("numeric", numeric, NUMERIC), ("categorical", categorical, CATEGORICAL)], remainder="drop")
    return Pipeline([("preprocess", prep), ("model", LinearRegression())])


def train_model(csv_path: str | Path, artifact_path: str | Path, test_size: float = 0.2, random_state: int = 42) -> dict[str, Any]:
    raw = pd.read_csv(csv_path)
    original_rows = int(len(raw))
    frame = prepare_frame(raw)
    # Only rows without a usable target are excluded. Feature nulls are imputed in-pipeline.
    valid = frame[TARGET].notna() & (frame[TARGET] > 0)
    removed = int((~valid).sum())
    frame = frame.loc[valid].copy()
    if len(frame) < 10:
        raise ValueError("At least 10 rows with a positive selling_price are required.")
    X, y = frame[FEATURES], frame[TARGET]
    # Keep every exact name/variant group in one split so duplicate and near-duplicate
    # listings for a named variant cannot appear on both sides of the evaluation.
    groups = frame["name"].astype(str).str.strip().str.casefold()
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_idx, test_idx = next(splitter.split(X, y, groups=groups))
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)
    pred = pipeline.predict(X_test)
    metrics = {"mae": float(mean_absolute_error(y_test, pred)), "rmse": float(np.sqrt(mean_squared_error(y_test, pred))), "r2": float(r2_score(y_test, pred))}
    bundle = {"pipeline": pipeline, "features": FEATURES, "metrics": metrics, "train_rows": len(X_train), "test_rows": len(X_test), "records_used": len(frame), "records_removed": removed, "removed_reason": "missing or non-positive selling_price only", "split_method": "80/20 GroupShuffleSplit by normalized full vehicle name/variant; identical named listings stay in one split", "source_rows": original_rows, "torque_excluded_reason": "Mixed Nm/kgm formats and inconsistent torque/RPM layouts are not safely normalized without validated parsing."}
    artifact_path = Path(artifact_path)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, artifact_path)
    return bundle


def prediction_row(payload: dict[str, Any]) -> pd.DataFrame:
    # Reuse the same parser as training; raw form values are accepted by the API.
    row = {"name": payload.get("name", ""), "year": payload.get("year"), "selling_price": np.nan,
           "km_driven": payload.get("km_driven"), "fuel": payload.get("fuel"), "seller_type": payload.get("seller_type"),
           "transmission": payload.get("transmission"), "owner": payload.get("owner"), "mileage": payload.get("mileage"),
           "engine": payload.get("engine"), "max_power": payload.get("max_power"), "torque": None, "seats": payload.get("seats")}
    return prepare_frame(pd.DataFrame([row]))[FEATURES]


def dataset_report(csv_path: str | Path) -> dict[str, Any]:
    df = pd.read_csv(csv_path)
    missing_columns = [c for c in REQUIRED if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing_columns)}")
    return {"filename": Path(csv_path).name, "records": int(len(df)), "columns": int(len(df.columns)), "column_names": list(df.columns),
            "missing": {k: int(v) for k, v in df.isna().sum().items()}, "duplicate_rows": int(df.duplicated().sum()),
            "categories": {k: sorted(df[k].dropna().astype(str).unique().tolist()) for k in ["fuel", "seller_type", "transmission", "owner"] if k in df},
            "brands": sorted(df["name"].dropna().map(normalize_brand).unique().tolist()) if "name" in df else [],
            "target_min": float(pd.to_numeric(df[TARGET], errors="coerce").min()) if TARGET in df else None,
            "target_median": float(pd.to_numeric(df[TARGET], errors="coerce").median()) if TARGET in df else None}
