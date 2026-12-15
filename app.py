"""AutoInsight Car Price Predictor web server powered by Starlette & Uvicorn."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from car_catalog import (
    BODY_TYPE_OPTIONS,
    CAR_CATALOG,
    FUEL_OPTIONS,
    OWNER_OPTIONS,
    TRANSMISSION_OPTIONS,
)
from history_store import add_history_entry, clear_history, delete_history_entry, list_history
from insights_service import compute_market_insights
from train_model import load_model, predict_with_details

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="16" fill="#5b4de6"/>'
    '<path d="M12 40h6l8-11c2.5-3 6-4.5 11-4.5h9c4 0 7 1.8 10 5l4 2.5v8h-6" '
    'fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="23" cy="42" r="5" fill="#fff"/>'
    '<circle cx="47" cy="42" r="5" fill="#fff"/>'
    "</svg>"
)


async def homepage(_: Request) -> FileResponse:
    return FileResponse(
        STATIC_DIR / "index.html",
        headers={"Cache-Control": "no-store, max-age=0"},
    )


async def favicon(_: Request) -> Response:
    return Response(content=FAVICON_SVG, media_type="image/svg+xml")


async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


async def get_catalog(_: Request) -> JSONResponse:
    return JSONResponse(
        {
            "brands": CAR_CATALOG,
            "fuel_options": FUEL_OPTIONS,
            "transmission_options": TRANSMISSION_OPTIONS,
            "owner_options": OWNER_OPTIONS,
            "body_type_options": BODY_TYPE_OPTIONS,
        }
    )


async def post_predict(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body."}, status_code=400)

    if not isinstance(payload, dict):
        return JSONResponse({"error": "Expected a JSON object of car attributes."}, status_code=400)

    save_history = bool(payload.get("save_history", True))

    try:
        result = predict_with_details(payload)
    except (ValueError, TypeError) as exc:
        return JSONResponse({"error": f"Invalid input parameter: {exc}"}, status_code=422)

    history_entry = add_history_entry(result) if save_history else None
    return JSONResponse({"prediction": result, "history_entry": history_entry})


async def get_insights(request: Request) -> JSONResponse:
    timeframe = request.query_params.get("range", "1Y")
    return JSONResponse(compute_market_insights(timeframe))


async def get_history(_: Request) -> JSONResponse:
    return JSONResponse({"items": list_history()})


async def remove_history_item(request: Request) -> JSONResponse:
    entry_id = request.path_params["entry_id"]
    deleted = delete_history_entry(entry_id)
    if not deleted:
        return JSONResponse({"error": "History item not found."}, status_code=404)
    return JSONResponse({"deleted": True})


async def clear_all_history(_: Request) -> JSONResponse:
    clear_history()
    return JSONResponse({"cleared": True})


@asynccontextmanager
async def lifespan(_: Starlette):
    load_model()
    yield


routes = [
    Route("/", homepage, methods=["GET"]),
    Route("/favicon.ico", favicon, methods=["GET"]),
    Route("/api/health", health, methods=["GET"]),
    Route("/api/catalog", get_catalog, methods=["GET"]),
    Route("/api/predict", post_predict, methods=["POST"]),
    Route("/api/insights", get_insights, methods=["GET"]),
    Route("/api/history", get_history, methods=["GET"]),
    Route("/api/history", clear_all_history, methods=["DELETE"]),
    Route("/api/history/{entry_id}", remove_history_item, methods=["DELETE"]),
    Mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static"),
]

app = Starlette(routes=routes, lifespan=lifespan)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8502"))
    uvicorn.run("app:app", host="127.0.0.1", port=port, reload=False)
