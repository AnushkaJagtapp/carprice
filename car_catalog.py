"""Canonical car catalog with realistic brand/model specs and market share metadata."""

from typing import Any, Dict, List

CAR_CATALOG: Dict[str, Dict[str, Any]] = {
    "Toyota": {
        "market_share": 28.4,
        "color": "#6366f1",
        "models": {
            "Camry": {"body_type": "Sedan", "base_price": 3250000, "engine": 2487, "mileage": 19.1, "seats": 5},
            "Fortuner": {"body_type": "SUV", "base_price": 3950000, "engine": 2755, "mileage": 14.2, "seats": 7},
            "Innova Hycross": {"body_type": "MPV", "base_price": 2650000, "engine": 1987, "mileage": 21.1, "seats": 7},
            "Corolla Altis": {"body_type": "Sedan", "base_price": 1950000, "engine": 1798, "mileage": 16.5, "seats": 5},
            "Glanza": {"body_type": "Hatchback", "base_price": 880000, "engine": 1197, "mileage": 22.3, "seats": 5},
        },
    },
    "Maruti Suzuki": {
        "market_share": 26.1,
        "color": "#0ea5e9",
        "models": {
            "Grand Vitara": {"body_type": "SUV", "base_price": 1580000, "engine": 1462, "mileage": 21.1, "seats": 5},
            "Brezza": {"body_type": "SUV", "base_price": 1180000, "engine": 1462, "mileage": 19.8, "seats": 5},
            "Ciaz": {"body_type": "Sedan", "base_price": 1150000, "engine": 1462, "mileage": 20.6, "seats": 5},
            "Baleno": {"body_type": "Hatchback", "base_price": 860000, "engine": 1197, "mileage": 22.4, "seats": 5},
            "Swift": {"body_type": "Hatchback", "base_price": 790000, "engine": 1197, "mileage": 23.2, "seats": 5},
        },
    },
    "Hyundai": {
        "market_share": 22.8,
        "color": "#ec4899",
        "models": {
            "Verna": {"body_type": "Sedan", "base_price": 1980000, "engine": 1497, "mileage": 19.6, "seats": 5},
            "Creta": {"body_type": "SUV", "base_price": 1750000, "engine": 1497, "mileage": 18.4, "seats": 5},
            "Tucson": {"body_type": "SUV", "base_price": 3150000, "engine": 1999, "mileage": 15.8, "seats": 5},
            "i20": {"body_type": "Hatchback", "base_price": 980000, "engine": 1197, "mileage": 20.3, "seats": 5},
        },
    },
    "Honda": {
        "market_share": 15.3,
        "color": "#f97316",
        "models": {
            "City": {"body_type": "Sedan", "base_price": 2050000, "engine": 1498, "mileage": 18.4, "seats": 5},
            "Elevate": {"body_type": "SUV", "base_price": 1580000, "engine": 1498, "mileage": 16.9, "seats": 5},
            "Civic": {"body_type": "Sedan", "base_price": 2250000, "engine": 1799, "mileage": 16.5, "seats": 5},
            "Amaze": {"body_type": "Sedan", "base_price": 920000, "engine": 1199, "mileage": 18.6, "seats": 5},
        },
    },
    "BMW": {
        "market_share": 2.4,
        "color": "#8b5cf6",
        "models": {
            "3 Series": {"body_type": "Luxury", "base_price": 5200000, "engine": 1998, "mileage": 16.1, "seats": 5},
            "5 Series": {"body_type": "Luxury", "base_price": 6850000, "engine": 1998, "mileage": 15.5, "seats": 5},
            "X1": {"body_type": "SUV", "base_price": 4950000, "engine": 1995, "mileage": 16.3, "seats": 5},
            "X5": {"body_type": "Luxury", "base_price": 9200000, "engine": 2998, "mileage": 12.0, "seats": 5},
        },
    },
    "Kia": {
        "market_share": 1.8,
        "color": "#14b8a6",
        "models": {
            "Seltos": {"body_type": "SUV", "base_price": 1720000, "engine": 1497, "mileage": 18.0, "seats": 5},
            "Carens": {"body_type": "MPV", "base_price": 1480000, "engine": 1497, "mileage": 17.5, "seats": 7},
            "Sonet": {"body_type": "SUV", "base_price": 1180000, "engine": 1197, "mileage": 19.2, "seats": 5},
        },
    },
    "Tata": {
        "market_share": 1.4,
        "color": "#3b82f6",
        "models": {
            "Harrier": {"body_type": "SUV", "base_price": 2100000, "engine": 1956, "mileage": 16.8, "seats": 5},
            "Safari": {"body_type": "SUV", "base_price": 2350000, "engine": 1956, "mileage": 16.3, "seats": 7},
            "Nexon": {"body_type": "SUV", "base_price": 1220000, "engine": 1199, "mileage": 18.9, "seats": 5},
            "Altroz": {"body_type": "Hatchback", "base_price": 860000, "engine": 1199, "mileage": 19.3, "seats": 5},
        },
    },
    "Volkswagen": {
        "market_share": 0.9,
        "color": "#64748b",
        "models": {
            "Virtus": {"body_type": "Sedan", "base_price": 1580000, "engine": 1498, "mileage": 18.8, "seats": 5},
            "Taigun": {"body_type": "SUV", "base_price": 1620000, "engine": 1498, "mileage": 18.1, "seats": 5},
            "Polo": {"body_type": "Hatchback", "base_price": 920000, "engine": 999, "mileage": 18.2, "seats": 5},
        },
    },
    "Ford": {
        "market_share": 0.5,
        "color": "#f59e0b",
        "models": {
            "Endeavour": {"body_type": "SUV", "base_price": 3450000, "engine": 1996, "mileage": 13.9, "seats": 7},
            "EcoSport": {"body_type": "SUV", "base_price": 1080000, "engine": 1496, "mileage": 17.5, "seats": 5},
            "Figo": {"body_type": "Hatchback", "base_price": 760000, "engine": 1194, "mileage": 18.5, "seats": 5},
        },
    },
    "Renault": {
        "market_share": 0.4,
        "color": "#a855f7",
        "models": {
            "Duster": {"body_type": "SUV", "base_price": 1180000, "engine": 1498, "mileage": 16.5, "seats": 5},
            "Kiger": {"body_type": "SUV", "base_price": 860000, "engine": 999, "mileage": 19.1, "seats": 5},
            "Triber": {"body_type": "MPV", "base_price": 780000, "engine": 999, "mileage": 19.0, "seats": 7},
        },
    },
}

COMPANY_ALIASES: Dict[str, str] = {
    "Maruti": "Maruti Suzuki",
}

FUEL_OPTIONS: List[str] = ["Petrol", "Diesel", "CNG", "Electric"]
TRANSMISSION_OPTIONS: List[str] = ["Automatic", "Manual"]
OWNER_OPTIONS: List[str] = [
    "First Owner",
    "Second Owner",
    "Third Owner",
    "Fourth Owner and Above",
]
BODY_TYPE_OPTIONS: List[str] = ["Hatchback", "Sedan", "SUV", "MPV", "Luxury"]


def normalize_company(company: str) -> str:
    """Normalize company aliases such as 'Maruti' -> 'Maruti Suzuki'."""
    return COMPANY_ALIASES.get(company, company)


def get_default_model(company: str) -> str:
    """Return the flagship/first model for a given brand."""
    canonical = normalize_company(company)
    brand_info = CAR_CATALOG.get(canonical)
    if not brand_info:
        return "Sedan"
    return next(iter(brand_info["models"].keys()))


def get_model_specs(company: str, car_model: str | None = None) -> Dict[str, Any]:
    """Return specs for a brand and model, falling back to the brand's default model."""
    canonical = normalize_company(company)
    brand_info = CAR_CATALOG.get(canonical, CAR_CATALOG["Toyota"])
    models = brand_info["models"]
    chosen_model = car_model if car_model in models else next(iter(models.keys()))
    specs = dict(models[chosen_model])
    specs["company"] = canonical
    specs["model"] = chosen_model
    return specs
