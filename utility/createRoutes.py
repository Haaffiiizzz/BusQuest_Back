import json


# Build the example trips shown on the map. Run this after converting the GTFS text files.
with open("data/main/routes.json", "r") as file:
    allRoutes = json.load(file)

with open("data/main/trips.json", "r") as file:
    allTrips = json.load(file)

# Stop times tell us which stops belong to a trip. The stop records supply their public codes.
with open("data/main/stop_times.json", "r") as file:
    allStopTimes = json.load(file)

with open("data/main/stops.json", "r") as file:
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
with open("data/main/routes_data.json", "w") as file:
    json.dump(routesData, file, indent=4)