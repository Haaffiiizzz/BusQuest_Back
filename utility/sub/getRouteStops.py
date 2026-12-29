import json

# Choose the route for a separate stop report. This file does not change the map.
testRoute = "BLUE"

with open("data/main/trips.json", "r") as tripsFile, \
    open("data/main/stop_times.json", "r") as stopTimesFile, \
    open("data/main/stops.json", "r") as stopsFile, \
    open(f"data/routes/{testRoute}_stops.json", "w") as resultFile:
    #open all files at once

    allTrips = json.load(tripsFile)
    allStopTimes = json.load(stopTimesFile)
    allStops = json.load(stopsFile)

    # Collect all visits for the selected route in one list.
    result = []
    testRouteTrips = allTrips[testRoute]

    # Only inspect direction 1. The same stop can appear many times across scheduled trips.
    for trip in filter(lambda x: x["direction_id"] == "1", testRouteTrips):
        tripId = trip["trip_id"]

        # Follow each stop ID from the timetable to its stop record.
        for stopTime in allStopTimes[tripId]:
            stopId = stopTime["stop_id"]
            stop = allStops[stopId]

            result.append(stop)

    # This report can be longer than the app list, which shows one example trip per direction.
    json.dump(result, resultFile, indent=4)










