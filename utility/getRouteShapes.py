import json

# Create a separate report of example paths. The live API reads routes_data.json from createRoutes.py.
with open("data/main/trips.json", "r") as file:
    allTrips = json.load(file)

with open("data/main/stop_times.json", "r") as file:
    allStopTimes = json.load(file)


routeShapes = {}

# Group the path choices by route number and direction, like the two levels of selection in the app.
for routeID, trips in allTrips.items():
    routeShapes[routeID] = {}

    for trip in trips:
        tripID = trip["trip_id"]
        directionID = trip["direction_id"]
        stopCount = len(allStopTimes[tripID])

        # Record the first trip as the starting path for this direction.
        if directionID not in routeShapes[routeID]:
            routeShapes[routeID][directionID] = {
                "trip_id": tripID,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount
            }
            continue

        currentBest = routeShapes[routeID][directionID]

        # Replace it only when another trip serves more stops. Equal counts keep the earlier trip.
        if stopCount > currentBest["stop_count"]:
            routeShapes[routeID][directionID] = {
                "trip_id": tripID,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount
            }


# This report lists shape IDs for inspection. The actual line coordinates live in shapes.json.
with open("data/routes/route_shapes.json", "w") as file:
    json.dump(routeShapes, file, indent=4)