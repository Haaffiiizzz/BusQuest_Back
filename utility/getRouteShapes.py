import json

# Create a separate report of example paths. The live API reads routes_data.json from createRoutes.py.
with open("data/main/trips.json", "r") as file:
    allTrips = json.load(file)

with open("data/main/stop_times.json", "r") as file:
    allStopTimes = json.load(file)


routeShapes = {}

# Group the path choices by route number and direction, like the two levels of selection in the app.
for routeId, trips in allTrips.items():
    routeShapes[routeId] = {}

    for trip in trips:
        tripId = trip["trip_id"]
        directionId = trip["direction_id"]
        stopCount = len(allStopTimes[tripId])

        # Record the first trip as the starting path for this direction.
        if directionId not in routeShapes[routeId]:
            routeShapes[routeId][directionId] = {
                "trip_id": tripId,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount
            }
            continue

        currentBest = routeShapes[routeId][directionId]

        # Replace it only when another trip serves more stops. Equal counts keep the earlier trip.
        if stopCount > currentBest["stop_count"]:
            routeShapes[routeId][directionId] = {
                "trip_id": tripId,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount
            }


# This report lists shape IDs for inspection. The actual line coordinates live in shapes.json.
with open("data/routes/route_shapes.json", "w") as file:
    json.dump(routeShapes, file, indent=4)