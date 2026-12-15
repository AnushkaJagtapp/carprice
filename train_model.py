import csv
import os
import pickle
from datetime import datetime
from typing import Any, Dict, List

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

from car_catalog import get_default_model, get_model_specs, normalize_company

MODEL_PATH = os.path.join(os.path.dirname(__file__), "car_price_model.pkl")
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "car_price_sample_data.csv")
_CACHED_PAYLOAD: Dict[str, Any] | None = None


def build_dataset() -> List[Dict[str, Any]]:
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = []
            for row in reader:
                company = normalize_company(row["company"])
                model_name = row.get("model") or get_default_model(company)
                rows.append(
                    {
                        "company": company,
                        "model": model_name,
                        "year": int(row["year"]),
                        "kms_driven": int(row["kms_driven"]),
                        "fuel_type": row["fuel_type"],
                        "transmission": row["transmission"],
                        "owner_type": row["owner_type"],
                        "body_type": row["body_type"],
                        "mileage": float(row["mileage"]),
                        "engine": int(row["engine"]),
                        "seats": int(row["seats"]),
                        "price": float(row["price"]),
                    }
                )
            if rows:
                return rows

    return [
        {"company": "Toyota", "model": "Camry", "year": 2021, "kms_driven": 35000, "fuel_type": "Petrol", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "Sedan", "mileage": 19.1, "engine": 2487, "seats": 5, "price": 1875000},
        {"company": "Honda", "model": "City", "year": 2022, "kms_driven": 24000, "fuel_type": "Petrol", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "Sedan", "mileage": 18.4, "engine": 1498, "seats": 5, "price": 1680000},
        {"company": "Hyundai", "model": "Verna", "year": 2021, "kms_driven": 42000, "fuel_type": "Diesel", "transmission": "Manual", "owner_type": "First Owner", "body_type": "Sedan", "mileage": 19.6, "engine": 1497, "seats": 5, "price": 1560000},
        {"company": "BMW", "model": "3 Series", "year": 2021, "kms_driven": 18000, "fuel_type": "Petrol", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "Luxury", "mileage": 16.1, "engine": 1998, "seats": 5, "price": 3450000},
        {"company": "Maruti Suzuki", "model": "Brezza", "year": 2022, "kms_driven": 22000, "fuel_type": "Petrol", "transmission": "Manual", "owner_type": "First Owner", "body_type": "SUV", "mileage": 19.8, "engine": 1462, "seats": 5, "price": 980000},
    ]


def encode_features(records: List[Dict[str, Any]], feature_maps: Dict[str, Dict[str, int]], current_year: int) -> np.ndarray:
    """Encode the 11 core tabular car attributes into a numeric matrix."""
    encoded = []
    for record in records:
        company = normalize_company(record.get("company", "Unknown"))
        encoded.append(
            [
                feature_maps.get("company", {}).get(company, 0),
                float(record.get("year", current_year)),
                float(record.get("kms_driven", 0)),
                feature_maps.get("fuel", {}).get(record.get("fuel_type", "Unknown"), 0),
                feature_maps.get("transmission", {}).get(record.get("transmission", "Unknown"), 0),
                feature_maps.get("owner", {}).get(record.get("owner_type", "Unknown"), 0),
                feature_maps.get("body_type", {}).get(record.get("body_type", "Unknown"), 0),
                float(record.get("mileage", 0.0)),
                float(record.get("engine", 0)),
                float(record.get("seats", 0)),
                float(current_year - int(record.get("year", current_year))),
            ]
        )
    return np.array(encoded, dtype=float)


def _encode_full_features(records: List[Dict[str, Any]], feature_maps: Dict[str, Dict[str, int]], current_year: int) -> np.ndarray:
    """Encode the 11 core features plus model identity and catalog base price signal."""
    base_matrix = encode_features(records, feature_maps, current_year)
    extra_cols = []
    for record in records:
        specs = get_model_specs(record.get("company", "Toyota"), record.get("model"))
        model_code = feature_maps.get("model", {}).get(specs["model"], 0)
        extra_cols.append([float(model_code), float(specs["base_price"])])
    return np.hstack([base_matrix, np.array(extra_cols, dtype=float)])


def train_model() -> Dict[str, Any]:
    global _CACHED_PAYLOAD
    data = build_dataset()
    current_year = datetime.now().year

    feature_maps = {
        "company": {name: idx for idx, name in enumerate(sorted({row["company"] for row in data}))},
        "model": {name: idx for idx, name in enumerate(sorted({row["model"] for row in data}))},
        "fuel": {name: idx for idx, name in enumerate(sorted({row["fuel_type"] for row in data}))},
        "transmission": {name: idx for idx, name in enumerate(sorted({row["transmission"] for row in data}))},
        "owner": {name: idx for idx, name in enumerate(sorted({row["owner_type"] for row in data}))},
        "body_type": {name: idx for idx, name in enumerate(sorted({row["body_type"] for row in data}))},
    }

    X = _encode_full_features(data, feature_maps, current_year)
    y = np.array([row["price"] for row in data], dtype=float)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=150, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    score = r2_score(y_test, preds)
    print(f"Model R2 score: {score:.3f}")

    payload = {"model": model, "feature_maps": feature_maps, "current_year": current_year}
    with open(MODEL_PATH, "wb") as handle:
        pickle.dump(payload, handle)

    _CACHED_PAYLOAD = payload
    return payload


def load_model() -> Dict[str, Any]:
    global _CACHED_PAYLOAD
    if _CACHED_PAYLOAD is not None:
        return _CACHED_PAYLOAD

    if not os.path.exists(MODEL_PATH):
        return train_model()

    try:
        with open(MODEL_PATH, "rb") as handle:
            payload = pickle.load(handle)
    except Exception:
        return train_model()

    model = payload.get("model")
    feature_maps = payload.get("feature_maps", {})
    expected_feature_count = 13

    if model is None or feature_maps is None:
        return train_model()

    if "body_type" not in feature_maps or "model" not in feature_maps:
        return train_model()

    if getattr(model, "n_features_in_", None) is not None and model.n_features_in_ != expected_feature_count:
        return train_model()

    _CACHED_PAYLOAD = payload
    return payload


def _normalize_input_features(features: Dict[str, Any]) -> Dict[str, Any]:
    company = normalize_company(str(features.get("company") or "Toyota"))
    specs = get_model_specs(company, features.get("model"))
    return {
        "company": specs["company"],
        "model": specs["model"],
        "year": int(features.get("year") or 2021),
        "kms_driven": int(features.get("kms_driven") if features.get("kms_driven") is not None else 35000),
        "fuel_type": str(features.get("fuel_type") or "Petrol"),
        "transmission": str(features.get("transmission") or "Automatic"),
        "owner_type": str(features.get("owner_type") or "First Owner"),
        "body_type": str(features.get("body_type") or specs["body_type"]),
        "mileage": float(features.get("mileage") if features.get("mileage") is not None else specs["mileage"]),
        "engine": int(features.get("engine") if features.get("engine") is not None else specs["engine"]),
        "seats": int(features.get("seats") if features.get("seats") is not None else specs["seats"]),
    }


def predict_with_details(features: Dict[str, Any]) -> Dict[str, Any]:
    """Predict selling price and tree-ensemble confidence range for a car specification."""
    payload = load_model()
    model = payload["model"]
    feature_maps = payload["feature_maps"]
    current_year = payload["current_year"]

    normalized = _normalize_input_features(features)
    encoded = _encode_full_features([normalized], feature_maps, current_year)

    tree_preds = np.array([tree.predict(encoded)[0] for tree in model.estimators_], dtype=float)
    mean_pred = float(np.mean(tree_preds))
    low_pred = max(mean_pred * 0.88, float(np.percentile(tree_preds, 30)))
    high_pred = min(mean_pred * 1.12, float(np.percentile(tree_preds, 70)))

    # Ensure a meaningful non-degenerate spread for display
    if high_pred - low_pred < mean_pred * 0.06:
        low_pred = mean_pred * 0.93
        high_pred = mean_pred * 1.07

    return {
        "price": round(mean_pred, 2),
        "range_low": round(low_pred, 2),
        "range_high": round(high_pred, 2),
        "price_lakhs": round(mean_pred / 100000.0, 2),
        "range_low_lakhs": round(low_pred / 100000.0, 1),
        "range_high_lakhs": round(high_pred / 100000.0, 1),
        "features": normalized,
    }


def predict_price(features: Dict[str, Any]) -> float:
    return float(predict_with_details(features)["price"])


if __name__ == "__main__":
    train_model()
