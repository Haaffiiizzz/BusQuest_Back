import csv
import json
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

app = FastAPI(title="BusQuest Transit")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081", "http://127.0.0.1:8081"],
    allow_methods=["GET"],
)

DATA = Path(__file__).resolve().parents[1] / "data"

# Only these transit files get a URL. Requests never supply a filesystem path.
JSON_FILES = {
    "routes": "main/routes.json",
    "routes_data": "main/routes_data.json",
    "shapes": "main/shapes.json",
    "stops": "main/stops.json",
    "stop_times": "main/stop_times.json",
    "trips": "main/trips.json",
    "route_shapes": "routes/route_shapes.json",
    "blue_stops": "routes/BLUE_stops.json",
}
GTFS_FILES = (
    "agency.txt", "calendar.txt", "calendar_dates.txt", "fare_attributes.txt",
    "fare_rules.txt", "feed_info.txt", "routes.txt", "shapes.txt", "stops.txt",
    "stop_times.txt", "trips.txt", "LICENCE",
)


def file_endpoint(path: Path, media_type: str):
    def serve():
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Transit file unavailable")
        # Send the file in chunks so even stop_times needs no JSON parsing here.
        return FileResponse(path, media_type=media_type)

    return serve


def register(url: str, path: Path, media_type: str, group: str):
    app.add_api_route(
        url,
        file_endpoint(path, media_type),
        methods=["GET"],
        name=path.name,
        tags=[group],
        response_class=FileResponse,
        responses={200: {"content": {media_type: {}}}, 404: {"description": "Missing file"}},
    )


for name, relative_path in JSON_FILES.items():
    register(f"/{name}", DATA / relative_path, "application/json", "Transit JSON")

for filename in GTFS_FILES:
    register(f"/gtfs/{filename}", DATA / "raw gtfs" / filename, "text/plain", "Raw GTFS")


FEED_FILES = (
    DATA / "main/routes_data.json",
    DATA / "main/shapes.json",
    DATA / "main/trips.json",
    DATA / "raw gtfs/stops.txt",
)


# File modification times form the cache key so a new feed replaces the old one.
@lru_cache(maxsize=1)
def load_feed(versions: tuple[int, ...]):
    routes, shapes, trips = (json.loads(path.read_bytes()) for path in FEED_FILES[:3])
    headsigns = {
        trip["trip_id"]: trip["trip_headsign"]
        for group in trips.values() for trip in group
    }

    # The generated JSON splits some quoted stop names at commas.
    # Read the original coordinates by stop code while keeping the trip order.
    with FEED_FILES[3].open(encoding="utf-8-sig", newline="") as source:
        stops = {
            row["stop_code"]: {
                "code": row["stop_code"],
                "name": row["stop_name"],
                "latitude": float(row["stop_lat"]),
                "longitude": float(row["stop_lon"]),
            }
            for row in csv.DictReader(source)
        }
    return routes, shapes, headsigns, stops


@app.get("/routes/{route_id}", tags=["Transit JSON"])
def get_route(route_id: str):
    """Return the representative trip for each direction with ordered map coordinates."""
    try:
        routes, shapes, headsigns, stops = load_feed(tuple(p.stat().st_mtime_ns for p in FEED_FILES))
        route = routes.get(route_id)
        if route is None:
            raise HTTPException(status_code=404, detail="Unknown route")

        directions = []
        for key, trip in route["directions"].items():
            points = sorted(shapes[trip["shape_id"]], key=lambda p: int(p["shape_pt_sequence"]))
            if len(points) < 2 or not trip["stops"]:
                raise ValueError("Incomplete route")
            directions.append({
                "id": key,
                "destination": headsigns[trip["trip_id"]],
                "coordinates": [
                    {"latitude": float(p["shape_pt_lat"]), "longitude": float(p["shape_pt_lon"])}
                    for p in points
                ],
                "stops": [stops[stop["stop_code"]] for stop in trip["stops"]],
            })
        return directions
    except (OSError, KeyError, ValueError, TypeError) as error:
        raise HTTPException(status_code=503, detail="Route data unavailable") from error

