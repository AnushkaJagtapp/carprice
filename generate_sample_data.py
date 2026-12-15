import csv
import random
from pathlib import Path

from car_catalog import CAR_CATALOG, FUEL_OPTIONS, OWNER_OPTIONS, TRANSMISSION_OPTIONS

random.seed(42)

FUEL_FACTORS = {"Petrol": 1.00, "Diesel": 1.07, "CNG": 0.84, "Electric": 1.18}
TRANSMISSION_FACTORS = {"Manual": 0.94, "Automatic": 1.07}
OWNER_PENALTIES = {
    "First Owner": 1.00,
    "Second Owner": 0.88,
    "Third Owner": 0.76,
    "Fourth Owner and Above": 0.64,
}


def generate_dataset(num_rows: int = 1200) -> list[dict]:
    """Generate synthetic Indian market car pricing rows aligned with CAR_CATALOG."""
    brands = list(CAR_CATALOG.keys())
    weights = [CAR_CATALOG[b]["market_share"] for b in brands]

    rows = []
    for _ in range(num_rows):
        company = random.choices(brands, weights=weights, k=1)[0]
        model_name = random.choice(list(CAR_CATALOG[company]["models"].keys()))
        specs = CAR_CATALOG[company]["models"][model_name]

        year = random.randint(2010, 2026)
        fuel = random.choice(FUEL_OPTIONS)
        transmission = random.choice(TRANSMISSION_OPTIONS)
        owner = random.choices(OWNER_OPTIONS, weights=[0.55, 0.28, 0.12, 0.05], k=1)[0]

        age = max(1, 2026 - year)
        kms = random.randint(max(3000, age * 3500), min(195000, age * 18000 + 15000))
        mileage = round(max(8.5, specs["mileage"] + random.uniform(-2.5, 2.5)), 1)
        engine = specs["engine"]
        seats = specs["seats"]
        body_type = specs["body_type"]

        base = (
            specs["base_price"]
            * FUEL_FACTORS[fuel]
            * TRANSMISSION_FACTORS[transmission]
            * OWNER_PENALTIES[owner]
        )
        depreciation = 1.0 / (1.0 + age * 0.115)
        kms_factor = max(0.55, 1.0 - kms / 380000.0)
        mileage_factor = max(0.88, min(1.08, 1.0 + (mileage - specs["mileage"]) * 0.015))
        noise = random.uniform(0.95, 1.05)

        price = int(round(base * depreciation * kms_factor * mileage_factor * noise, -3))

        rows.append(
            {
                "company": company,
                "model": model_name,
                "year": year,
                "kms_driven": kms,
                "fuel_type": fuel,
                "transmission": transmission,
                "owner_type": owner,
                "body_type": body_type,
                "mileage": mileage,
                "engine": engine,
                "seats": seats,
                "price": max(150000, price),
            }
        )
    return rows


if __name__ == "__main__":
    generated = generate_dataset(1200)
    output_path = Path(__file__).resolve().parent / "data" / "car_price_sample_data.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "company",
        "model",
        "year",
        "kms_driven",
        "fuel_type",
        "transmission",
        "owner_type",
        "body_type",
        "mileage",
        "engine",
        "seats",
        "price",
    ]
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(generated)

    print(f"Created {len(generated)} sample rows at {output_path}")
