"""Display shared bus paths on opposite sides without editing the GTFS feed."""

from bisect import bisect_right
from itertools import pairwise
from math import cos, hypot, radians

# A visual adjustment for Winnipeg's right-hand traffic, not a measured lane position.
OFFSET_METRES = 3.5
TRANSITION_METRES = 12.0
METRES_PER_DEGREE = 111_195.0


def offsetSharedPaths(directions):
    """Adjust only edges travelled in reverse by the other direction of this route."""
    if len(directions) != 2 or OFFSET_METRES <= 0:
        return
    paths = [
        [(p["longitude"], p["latitude"]) for p in direction["coordinates"]]
        for direction in directions
    ]
    # Match both paths before moving either one. A crossing or shared stop alone is insufficient.
    reverseEdges = {(b, a) for a, b in pairwise(paths[1])}
    shared = set(pairwise(paths[0])) & reverseEdges
    if not shared:
        return
    opposite = {(b, a) for a, b in shared}
    for direction, path, edges in zip(directions, paths, (shared, opposite)):
        adjusted = _shiftRuns(path, edges)
        direction["coordinates"] = [{"longitude": x, "latitude": y} for x, y in adjusted]


def _shiftRuns(path, shared):
    # Keep each boundary point fixed so the next separate street stays exactly as supplied.
    result = [path[0]]
    start = 0
    for i, edge in enumerate(pairwise(path)):
        if edge in shared and edge[0] != edge[1]:
            continue
        if i > start:
            result.extend(_shiftRun(path[start:i + 1]))
        result.append(edge[1])
        start = i + 1
    if start < len(path) - 1:
        result.extend(_shiftRun(path[start:]))
    return result


def _shiftRun(points):
    # Use local east/north distances. Longitude degrees are shorter at Winnipeg's latitude.
    east = METRES_PER_DEGREE * cos(radians(points[0][1]))
    north = METRES_PER_DEGREE
    distances = [0.0]
    for (x, y), (u, v) in pairwise(points):
        distances.append(distances[-1] + hypot((u - x) * east, (v - y) * north))
    length = distances[-1]

    def at(distance):
        if distance <= 0:
            return points[0]
        if distance >= length:
            return points[-1]
        i = bisect_right(distances, distance) - 1
        fraction = (distance - distances[i]) / (distances[i + 1] - distances[i])
        x, y = points[i]
        u, v = points[i + 1]
        return x + fraction * (u - x), y + fraction * (v - y)

    # Add interior points even when the entire overlap is a single long straight edge.
    ramp = min(TRANSITION_METRES, length / 2)
    samples = set(distances[1:-1]) | {ramp, length - ramp}
    for distance in sorted(samples):
        x, y = at(distance)
        # Look ahead and behind the bend to smooth turns instead of offsetting each edge independently.
        a, b = at(distance - TRANSITION_METRES)
        c, d = at(distance + TRANSITION_METRES)
        dx, dy = (c - a) * east, (d - b) * north
        # Rotate the travel vector clockwise. Reduce the shift near splits and tight reversals.
        scale = OFFSET_METRES * min(1, distance / TRANSITION_METRES, (length - distance) / TRANSITION_METRES)
        scale /= max(hypot(dx, dy), TRANSITION_METRES)
        yield x + dy * scale / east, y - dx * scale / north
    yield points[-1]
