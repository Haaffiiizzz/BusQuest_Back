import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN_FOLDER = ROOT / "data" / "main"

def createRoutes():
    MAIN_FOLDER.mkdir(parents=True, exist_ok=True)

    # Build the example trips shown on the map. Run this after converting the GTFS text files.
    with open(MAIN_FOLDER / "routes.json", "r") as file:
        allRoutes = json.load(file)

    with open(MAIN_FOLDER / "trips.json", "r") as file:
        allTrips = json.load(file)

    # Stop times tell us which stops belong to a trip. The stop records supply their public codes.
    with open(MAIN_FOLDER / "stop_times.json", "r") as file:
        allStopTimes = json.load(file)

    with open(MAIN_FOLDER / "stops.json", "r") as file:
        allStops = json.load(file)


    routesData = {}


    # Group the scheduled trips under the route number a rider searches for.
    for routeId, trips in allTrips.items():

        route = allRoutes[routeId]

        routesData[routeId] = {
            "route": route,
            "directions": {}
        }

        # Compare trips within each direction so Switch can show a different path on the way back.
        for trip in trips:

            tripId = trip["trip_id"]
            directionId = trip["direction_id"]

            stopCount = len(allStopTimes[tripId])

            # Start with the first trip seen for this direction and remember its map shape.
            if directionId not in routesData[routeId]["directions"]:
                routesData[routeId]["directions"][directionId] = {
                    "trip_id": tripId,
                    "shape_id": trip["shape_id"],
                    "stop_count": stopCount,
                    "stops": []
                }

            currentTrip = routesData[routeId]["directions"][directionId]

            # Prefer the trip with more stops. A tie keeps the first trip, even if the paths differ.
            if stopCount > currentTrip["stop_count"]:
                routesData[routeId]["directions"][directionId] = {
                    "trip_id": tripId,
                    "shape_id": trip["shape_id"],
                    "stop_count": stopCount,
                    "stops": []
                }


    # Only expand the chosen trips into stop lists. These become the map circles and stop count.
    for routeId, routeData in routesData.items():

        for directionId, directionData in routeData["directions"].items():

            tripId = directionData["trip_id"]

            # Keep the order in the imported stop times, including repeated visits to a stop.
            for stopTime in allStopTimes[tripId]:

                stopId = stopTime["stop_id"]

                directionData["stops"].append(
                    allStops[stopId]
                )


    # The API reads this file when building the map. Publish after all related files are ready.
    with open(MAIN_FOLDER / "routes_data.json", "w") as file:
        json.dump(routesData, file, indent=4)

if __name__ == "__main__":
    createRoutes()