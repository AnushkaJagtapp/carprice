"""Persistent JSON storage for AutoInsight prediction history."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

HISTORY_PATH = Path(__file__).resolve().parent / "data" / "prediction_history.json"

DEFAULT_SEED_HISTORY: List[Dict[str, Any]] = [
    {
        "id": "seed-1",
        "timestamp_label": "Dec 14, 2026 • 09:45 PM",
        "car_details": "Toyota Camry (2021, Petrol)",
        "price": 1875000.0,
        "price_lakhs": 18.75,
        "range_low_lakhs": 17.5,
        "range_high_lakhs": 20.0,
        "features": {
            "company": "Toyota",
            "model": "Camry",
            "year": 2021,
            "kms_driven": 35000,
            "fuel_type": "Petrol",
            "transmission": "Automatic",
            "owner_type": "First Owner",
            "body_type": "Sedan",
            "mileage": 19.1,
            "engine": 2487,
            "seats": 5,
        },
    },
    {
        "id": "seed-2",
        "timestamp_label": "Dec 10, 2026 • 02:20 PM",
        "car_details": "Honda City (2022, Petrol)",
        "price": 1680000.0,
        "price_lakhs": 16.80,
        "range_low_lakhs": 15.6,
        "range_high_lakhs": 17.9,
        "features": {
            "company": "Honda",
            "model": "City",
            "year": 2022,
            "kms_driven": 24000,
            "fuel_type": "Petrol",
            "transmission": "Automatic",
            "owner_type": "First Owner",
            "body_type": "Sedan",
            "mileage": 18.4,
            "engine": 1498,
            "seats": 5,
        },
    },
    {
        "id": "seed-3",
        "timestamp_label": "Dec 08, 2026 • 11:12 AM",
        "car_details": "Hyundai Verna (2021, Diesel)",
        "price": 1560000.0,
        "price_lakhs": 15.60,
        "range_low_lakhs": 14.5,
        "range_high_lakhs": 16.7,
        "features": {
            "company": "Hyundai",
            "model": "Verna",
            "year": 2021,
            "kms_driven": 42000,
            "fuel_type": "Diesel",
            "transmission": "Manual",
            "owner_type": "First Owner",
            "body_type": "Sedan",
            "mileage": 19.6,
            "engine": 1497,
            "seats": 5,
        },
    },
]


def _ensure_history_file(path: Path = HISTORY_PATH) -> None:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DEFAULT_SEED_HISTORY, indent=2), encoding="utf-8")


def list_history(path: Path = HISTORY_PATH) -> List[Dict[str, Any]]:
    _ensure_history_file(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def _save_history(entries: List[Dict[str, Any]], path: Path = HISTORY_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2), encoding="utf-8")


def add_history_entry(prediction: Dict[str, Any], path: Path = HISTORY_PATH) -> Dict[str, Any]:
    entries = list_history(path)
    feat = prediction["features"]
    timestamp_label = datetime.now().strftime("%b %d, %Y • %I:%M %p")
    entry = {
        "id": uuid.uuid4().hex[:10],
        "timestamp_label": timestamp_label,
        "car_details": f"{feat['company']} {feat['model']} ({feat['year']}, {feat['fuel_type']})",
        "price": prediction["price"],
        "price_lakhs": prediction["price_lakhs"],
        "range_low_lakhs": prediction["range_low_lakhs"],
        "range_high_lakhs": prediction["range_high_lakhs"],
        "features": feat,
    }
    entries.insert(0, entry)
    _save_history(entries[:50], path)
    return entry


def delete_history_entry(entry_id: str, path: Path = HISTORY_PATH) -> bool:
    entries = list_history(path)
    remaining = [item for item in entries if item.get("id") != entry_id]
    if len(remaining) == len(entries):
        return False
    _save_history(remaining, path)
    return True


def clear_history(path: Path = HISTORY_PATH) -> None:
    _save_history([], path)
