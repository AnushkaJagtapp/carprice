import os

from train_model import encode_features, predict_price


def test_encode_features_includes_extended_car_attributes():
    data = [
        {
            "company": "Toyota",
            "year": 2020,
            "kms_driven": 20000,
            "fuel_type": "Petrol",
            "transmission": "Manual",
            "owner_type": "First Owner",
            "body_type": "SUV",
            "mileage": 18.5,
            "engine": 2000,
            "seats": 5,
            "price": 900000,
        }
    ]
    feature_maps = {
        "company": {"Toyota": 0},
        "fuel": {"Petrol": 0},
        "transmission": {"Manual": 0},
        "owner": {"First Owner": 0},
        "body_type": {"SUV": 0},
    }

    encoded = encode_features(data, feature_maps, 2026)

    assert encoded.shape[1] == 11


def test_predict_price_returns_positive_value():
    sample = {
        "company": "Toyota",
        "year": 2018,
        "kms_driven": 25000,
        "fuel_type": "Petrol",
        "transmission": "Manual",
        "owner_type": "First Owner",
        "body_type": "SUV",
        "mileage": 18.5,
        "engine": 2000,
        "seats": 5,
    }

    price = predict_price(sample)

    assert price > 0
    assert isinstance(price, float)
