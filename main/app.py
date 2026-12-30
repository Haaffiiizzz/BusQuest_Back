import csv
import json
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from main.route_geometry import offsetSharedPaths
from update_transit import STAMP

from main.routers import auth

# The Bus routes screen uses these two GET endpoints. Browser clients can read them across origins.
app = FastAPI(title="BusQuest Transit")
app.include_router(auth.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
)

# Resolve the feed relative to this project so the server can start from another directory.
DATA = Path(__file__).resolve().parents[1] / "data"

# The first three files connect a direction to its path and destination.
# The last two provide the stop markers and the searchable list of buses.
FEED_FILES = (
    DATA / "main/routes_data.json",
    DATA / "main/shapes.json",
    DATA / "main/trips.json",
    DATA / "raw gtfs/stops.txt",
    DATA / "main/routes.json",
)


def camelField(field: str) -> str:
    first, *rest = field.split("_")
    return first + "".join(word.capitalize() for word in rest)


def readLastChanged():
    # Only the publication timestamp is needed to check for updates.
    try:
        stamp = json.loads(STAMP.read_bytes())["lastChanged"]
        # A missing or invalid time must not make a phone discard its saved routes.
        if type(stamp) is not int or stamp <= 0:
            raise ValueError("Invalid timestamp")
        return stamp
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise HTTPException(status_code=503, detail="Transit timestamp unavailable") from error


# Reuse the prepared response until a new timestamp is published.
@lru_cache(maxsize=1)
def buildSnapshot(lastChanged: int):
    routes, shapes, trips = (json.loads(path.read_bytes()) for path in FEED_FILES[:3])
    # The trip headsign becomes the destination shown after "To" in the top panel.
    headsigns = {
        trip["trip_id"]: trip["trip_headsign"]
        for group in trips.values() for trip in group
    }

    # The generated JSON splits some quoted stop names at commas.
    # Read the original coordinates by stop code while keeping the trip order.
    with FEED_FILES[3].open(encoding="utf-8-sig", newline="") as source:
        # The code links each stop in a trip to the name and number shown when a rider taps its circle.
        stops = {
            row["stop_code"]: {
                "code": row["stop_code"],
                "name": row["stop_name"],
                "latitude": float(row["stop_lat"]),
                "longitude": float(row["stop_lon"]),
            }
            for row in csv.DictReader(source)
        }
    # Every searchable route needs map data. Reject a partial import before phones save it.
    # Translate GTFS column names once. Keep route IDs and field values exactly as published.
    rawCatalog = json.loads(FEED_FILES[4].read_bytes())
    catalog = {
        routeId: {camelField(field): value for field, value in route.items()}
        for routeId, route in rawCatalog.items()
    }
    if not catalog or catalog.keys() != routes.keys():
        raise ValueError("Incomplete route catalog")

    # Keep all directions together so Switch can redraw the map without another download.
    for routeId, route in catalog.items():
        directions = []
        for key, trip in routes[routeId]["directions"].items():
            # Sort numerically so point 10 follows point 9 when the map draws the colored line.
            points = sorted(shapes[trip["shape_id"]], key=lambda p: int(p["shape_pt_sequence"]))
            # The map needs at least two points for a line and one stop for the trip details.
            if len(points) < 2 or not trip["stops"]:
                raise ValueError("Incomplete route")
            directions.append({
                "id": key,
                "destination": headsigns[trip["trip_id"]],
                "coordinates": [
                    {"latitude": float(p["shape_pt_lat"]), "longitude": float(p["shape_pt_lon"])}
                    for p in points
                ],
                # The app draws one circle per stop and uses the list length for the stop count.
                "stops": [stops[stop["stop_code"]] for stop in trip["stops"]],
            })
        if not directions:
            raise ValueError("Missing directions")
        # Separate shared map lines once per publication. Stops stay at their original coordinates.
        offsetSharedPaths(directions)
        route["directions"] = directions

    # Send the publication time and routes together so the phone can save them as one file.
    return json.dumps(
        {"lastChanged": lastChanged, "routes": catalog, "stops": list(stops.values())},
        separators=(",", ":"), allow_nan=False,
    ).encode()


@app.get("/")
def hello():
    return "hello"
# Reopening Bus routes with a saved copy only needs this small check.
@app.get("/transit/lastChanged")
def lastChanged(response: Response):
    """Return just the published timestamp in Unix milliseconds."""
    # Ask intermediaries to leave the timestamp uncached so phones see a new publication.
    response.headers["Cache-Control"] = "no-store"
    return {"lastChanged": readLastChanged()}


# The app downloads the full map on first use or when the published time is newer.
@app.get("/transit")
def transit(requestedAt: int | None = None):
    """Send the full feed. The client request time never determines freshness."""
    try:
        body = buildSnapshot(readLastChanged())
    # A failed download lets the app keep its last working map or offer Retry on first use.
    except (OSError, KeyError, ValueError, TypeError, AttributeError, csv.Error) as error:
        raise HTTPException(status_code=503, detail="Transit data unavailable") from error
    return Response(body, media_type="application/json", headers={"Cache-Control": "no-store"})
