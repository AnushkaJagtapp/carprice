import asyncio
import json

from app import app
from history_store import add_history_entry, clear_history, delete_history_entry, list_history
from insights_service import compute_market_insights
from train_model import predict_with_details


async def _call_asgi(method: str, path: str, body: dict | None = None, query: str = ""):
    raw_body = json.dumps(body).encode("utf-8") if body is not None else b""
    headers = [(b"content-type", b"application/json")] if body is not None else []
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query.encode("ascii"),
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8502),
    }

    sent = False

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": raw_body, "more_body": False}
        return {"type": "http.disconnect"}

    status_code = 500
    response_chunks = []

    async def send(message):
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = message["status"]
        elif message["type"] == "http.response.body":
            response_chunks.append(message.get("body", b""))

    await app(scope, receive, send)
    return status_code, b"".join(response_chunks)


def test_predict_with_details_returns_price_and_range():
    result = predict_with_details(
        {
            "company": "Toyota",
            "model": "Camry",
            "year": 2021,
            "kms_driven": 35000,
            "fuel_type": "Petrol",
            "transmission": "Automatic",
        }
    )

    assert result["price"] > 0
    assert result["range_low"] <= result["price"] <= result["range_high"]
    assert result["price_lakhs"] > 5.0
    assert result["features"]["body_type"] == "Sedan"


def test_compute_market_insights_timeframes():
    for tf in ("1Y", "3Y", "5Y"):
        insights = compute_market_insights(tf)
        assert insights["timeframe"] == tf
        assert insights["avg_price_lakhs"] > 0
        assert len(insights["trend_series"]) >= 3
        total_share = sum(b["share_pct"] for b in insights["top_brands"])
        assert 99.0 <= total_share <= 101.0


def test_history_store_crud(tmp_path):
    history_file = tmp_path / "history.json"
    initial = list_history(history_file)
    assert len(initial) == 3

    pred = predict_with_details({"company": "Honda", "model": "City", "year": 2022})
    entry = add_history_entry(pred, history_file)
    after_add = list_history(history_file)
    assert len(after_add) == 4
    assert after_add[0]["id"] == entry["id"]

    assert delete_history_entry(entry["id"], history_file) is True
    assert len(list_history(history_file)) == 3

    clear_history(history_file)
    assert list_history(history_file) == []


def test_asgi_routes_end_to_end():
    status, body = asyncio.run(_call_asgi("GET", "/"))
    assert status == 200
    assert b"AutoInsight" in body

    status, body = asyncio.run(_call_asgi("GET", "/api/health"))
    assert status == 200
    assert json.loads(body) == {"status": "ok"}

    status, body = asyncio.run(_call_asgi("GET", "/api/catalog"))
    assert status == 200
    catalog = json.loads(body)
    assert "Toyota" in catalog["brands"]
    assert "Camry" in catalog["brands"]["Toyota"]["models"]

    status, body = asyncio.run(_call_asgi("GET", "/api/insights", query="range=3Y"))
    assert status == 200
    assert json.loads(body)["timeframe"] == "3Y"

    status, body = asyncio.run(_call_asgi("GET", "/api/history"))
    assert status == 200
    assert isinstance(json.loads(body)["items"], list)
