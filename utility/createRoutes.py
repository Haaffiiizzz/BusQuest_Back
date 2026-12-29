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
for routeID, trips in allTrips.items():

    route = allRoutes[routeID]

    routesData[routeID] = {
        "route": route,
        "directions": {}
    }

    # Compare trips within each direction so Switch can show a different path on the way back.
    for trip in trips:

        tripID = trip["trip_id"]
        directionID = trip["direction_id"]

        stopCount = len(allStopTimes[tripID])

        # Start with the first trip seen for this direction and remember its map shape.
        if directionID not in routesData[routeID]["directions"]:
            routesData[routeID]["directions"][directionID] = {
                "trip_id": tripID,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount,
                "stops": []
            }

        currentTrip = routesData[routeID]["directions"][directionID]

        # Prefer the trip with more stops. A tie keeps the first trip, even if the paths differ.
        if stopCount > currentTrip["stop_count"]:
            routesData[routeID]["directions"][directionID] = {
                "trip_id": tripID,
                "shape_id": trip["shape_id"],
                "stop_count": stopCount,
                "stops": []
            }


# Only expand the chosen trips into stop lists. These become the map circles and stop count.
for routeID, routeData in routesData.items():

    for directionID, directionData in routeData["directions"].items():

        tripID = directionData["trip_id"]

        # Keep the order in the imported stop times, including repeated visits to a stop.
        for stopTime in allStopTimes[tripID]:

            stopID = stopTime["stop_id"]

            directionData["stops"].append(
                allStops[stopID]
            )


# The API reads this file when building the map. Publish after all related files are ready.
with open("data/main/routes_data.json", "w") as file:
    json.dump(routesData, file, indent=4)