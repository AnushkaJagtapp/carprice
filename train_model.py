import csv
import os
import pickle
from datetime import datetime
from typing import Any, Dict, List

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

MODEL_PATH = os.path.join(os.path.dirname(__file__), "car_price_model.pkl")
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "car_price_sample_data.csv")


def build_dataset() -> List[Dict[str, Any]]:
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = []
            for row in reader:
                rows.append(
                    {
                        "company": row["company"],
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
        {"company": "Toyota", "year": 2018, "kms_driven": 25000, "fuel_type": "Petrol", "transmission": "Manual", "owner_type": "First Owner", "body_type": "SUV", "mileage": 18.0, "engine": 2000, "seats": 5, "price": 950000},
        {"company": "Honda", "year": 2015, "kms_driven": 60000, "fuel_type": "Petrol", "transmission": "Manual", "owner_type": "Second Owner", "body_type": "Sedan", "mileage": 17.0, "engine": 1800, "seats": 5, "price": 650000},
        {"company": "Ford", "year": 2020, "kms_driven": 12000, "fuel_type": "Diesel", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "SUV", "mileage": 16.5, "engine": 2200, "seats": 7, "price": 1250000},
        {"company": "Maruti", "year": 2019, "kms_driven": 18000, "fuel_type": "Petrol", "transmission": "Manual", "owner_type": "First Owner", "body_type": "Hatchback", "mileage": 19.0, "engine": 1200, "seats": 5, "price": 780000},
        {"company": "Hyundai", "year": 2017, "kms_driven": 42000, "fuel_type": "Diesel", "transmission": "Manual", "owner_type": "Third Owner", "body_type": "Sedan", "mileage": 15.5, "engine": 1600, "seats": 5, "price": 700000},
        {"company": "BMW", "year": 2021, "kms_driven": 8000, "fuel_type": "Petrol", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "Luxury", "mileage": 14.0, "engine": 2500, "seats": 5, "price": 2600000},
        {"company": "Tata", "year": 2016, "kms_driven": 90000, "fuel_type": "Diesel", "transmission": "Manual", "owner_type": "Second Owner", "body_type": "SUV", "mileage": 16.0, "engine": 2000, "seats": 7, "price": 480000},
        {"company": "Kia", "year": 2022, "kms_driven": 10000, "fuel_type": "Petrol", "transmission": "Automatic", "owner_type": "First Owner", "body_type": "SUV", "mileage": 17.5, "engine": 1800, "seats": 5, "price": 1450000},
        {"company": "Renault", "year": 2014, "kms_driven": 75000, "fuel_type": "Diesel", "transmission": "Manual", "owner_type": "Third Owner", "body_type": "Hatchback", "mileage": 18.5, "engine": 1400, "seats": 5, "price": 420000},
        {"company": "Volkswagen", "year": 2013, "kms_driven": 95000, "fuel_type": "Petrol", "transmission": "Manual", "owner_type": "Second Owner", "body_type": "Sedan", "mileage": 15.0, "engine": 1600, "seats": 5, "price": 400000},
    ]


def encode_features(records: List[Dict[str, Any]], feature_maps: Dict[str, Dict[str, int]], current_year: int) -> np.ndarray:
    encoded = []
    for record in records:
        encoded.append(
            [
                feature_maps.get("company", {}).get(record.get("company", "Unknown"), 0),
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


def train_model() -> Dict[str, Any]:
    data = build_dataset()
    current_year = datetime.now().year

    feature_maps = {
        "company": {name: idx for idx, name in enumerate(sorted({row["company"] for row in data}))},
        "fuel": {name: idx for idx, name in enumerate(sorted({row["fuel_type"] for row in data}))},
        "transmission": {name: idx for idx, name in enumerate(sorted({row["transmission"] for row in data}))},
        "owner": {name: idx for idx, name in enumerate(sorted({row["owner_type"] for row in data}))},
        "body_type": {name: idx for idx, name in enumerate(sorted({row["body_type"] for row in data}))},
    }

    X = encode_features(data, feature_maps, current_year)
    y = np.array([row["price"] for row in data], dtype=float)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    score = r2_score(y_test, preds)
    print(f"Model R2 score: {score:.3f}")

    payload = {"model": model, "feature_maps": feature_maps, "current_year": current_year}
    with open(MODEL_PATH, "wb") as handle:
        pickle.dump(payload, handle)

    return payload


def load_model() -> Dict[str, Any]:
    if not os.path.exists(MODEL_PATH):
        return train_model()

    try:
        with open(MODEL_PATH, "rb") as handle:
            payload = pickle.load(handle)
    except Exception:
        return train_model()

    model = payload.get("model")
    feature_maps = payload.get("feature_maps", {})
    expected_feature_count = 11

    if model is None or feature_maps is None:
        return train_model()

    if "body_type" not in feature_maps:
        return train_model()

    if getattr(model, "n_features_in_", None) is not None and model.n_features_in_ != expected_feature_count:
        return train_model()

    return payload


def predict_price(features: Dict[str, Any]) -> float:
    payload = load_model()
    model = payload["model"]
    feature_maps = payload["feature_maps"]
    current_year = payload["current_year"]

    encoded = encode_features([features], feature_maps, current_year)
    prediction = model.predict(encoded)[0]
    return float(prediction)


if __name__ == "__main__":
    train_model()
