import json

# Choose a route to inspect in the terminal. This report leaves the published map unchanged.
testRoute = "BLUE"

# Load data
with open("data/main/trips.json", "r") as file:
    allTrips = json.load(file)

with open("data/main/stop_times.json", "r") as file:
    allStopTimes = json.load(file)

testRouteTrips = allTrips[testRoute]


# Organize shapes by direction
directionShapes = {}

# One direction can have several paths when some buses turn early or take a different street.
for trip in testRouteTrips:
    directionId = trip["direction_id"]
    shapeId = trip["shape_id"]
    tripId = trip["trip_id"]

    # Count stop visits to compare the coverage of trips on each path.
    stopCount = len(allStopTimes[tripId])

    if directionId not in directionShapes:
        directionShapes[directionId] = {}

    if shapeId not in directionShapes[directionId]:
        directionShapes[directionId][shapeId] = {
            "tripCount": 0,
            "maxStops": 0,
            "longestTripId": None
        }

    shape = directionShapes[directionId][shapeId]

    # Count how many trips use this shape
    shape["tripCount"] += 1

    # Keep track of the trip with the most stops
    if stopCount > shape["maxStops"]:
        shape["maxStops"] = stopCount
        shape["longestTripId"] = tripId


# Print results
for directionId, shapes in directionShapes.items():
    print(f"\nDirection {directionId}")
    print(f"Unique shapes: {len(shapes)}")

    # Compare how often each path runs with how many stops its longest trip serves.
    for shapeId, data in shapes.items():
        print(
            f"Shape {shapeId}: "
            f"{data['tripCount']} trips, "
            f"max {data['maxStops']} stops, "
            f"trip {data['longestTripId']}"
        )


# Find the shape with the most stops in each direction
print("\nRepresentative shapes")

for directionId, shapes in directionShapes.items():

    longestShapeId = None
    mostStops = 0

    # Use the largest stop count to explain why a less frequent path might appear on the map.
    for shapeId, data in shapes.items():
        if data["maxStops"] > mostStops:
            mostStops = data["maxStops"]
            longestShapeId = shapeId

    print(
        f"Direction {directionId}: "
        f"Shape {longestShapeId}, "
        f"{mostStops} stops"
    )