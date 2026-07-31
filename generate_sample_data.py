import csv
import random
from pathlib import Path

random.seed(42)

companies = {
    "Toyota": 1.08,
    "Honda": 1.04,
    "Ford": 1.10,
    "Maruti": 0.88,
    "Hyundai": 0.96,
    "BMW": 1.75,
    "Tata": 0.82,
    "Kia": 1.20,
    "Renault": 0.80,
    "Volkswagen": 1.00,
}
body_types = {"Hatchback": 0.90, "Sedan": 1.00, "SUV": 1.15, "MPV": 1.10, "Luxury": 1.40}
fuel_factors = {"Petrol": 1.00, "Diesel": 1.08, "CNG": 0.78, "Electric": 1.20}
transmission_factor = {"Manual": 0.96, "Automatic": 1.12}
owner_penalty = {
    "First Owner": 1.00,
    "Second Owner": 0.88,
    "Third Owner": 0.74,
    "Fourth Owner and Above": 0.62,
}

rows = []
for _ in range(600):
    company = random.choice(list(companies.keys()))
    year = random.randint(2010, 2025)
    body_type = random.choice(list(body_types.keys()))
    fuel = random.choice(list(fuel_factors.keys()))
    transmission = random.choice(list(transmission_factor.keys()))
    owner = random.choice(list(owner_penalty.keys()))
    kms = random.randint(2000, 180000)
    mileage = round(random.uniform(10.0, 24.0), 1)
    engine = random.choice([1200, 1400, 1600, 1800, 2000, 2200, 2500])
    seats = random.choice([4, 5, 7])

    age = 2026 - year
    base = (
        550000
        * companies[company]
        * body_types[body_type]
        * fuel_factors[fuel]
        * transmission_factor[transmission]
        * owner_penalty[owner]
    )
    depreciation = 1.0 / (1 + age * 0.07)
    mileage_factor = max(0.55, 1 - (mileage - 15) * 0.03)
    kms_factor = max(0.45, 1 - kms / 600000)
    engine_factor = 1 + (engine - 1600) / 6000
    seats_factor = 1 + (seats - 5) * 0.06
    price = round(
        base
        * depreciation
        * mileage_factor
        * kms_factor
        * engine_factor
        * seats_factor
        * random.uniform(0.85, 1.18),
        2,
    )

    rows.append(
        {
            "company": company,
            "year": year,
            "kms_driven": kms,
            "fuel_type": fuel,
            "transmission": transmission,
            "owner_type": owner,
            "body_type": body_type,
            "mileage": mileage,
            "engine": engine,
            "seats": seats,
            "price": int(price),
        }
    )

output_path = Path(__file__).resolve().parent / "data" / "car_price_sample_data.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "company",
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
        ],
    )
    writer.writeheader()
    writer.writerows(rows)

print(f"Created {len(rows)} sample rows at {output_path}")
