import unittest
from copy import deepcopy
from math import cos, hypot, radians

from main.route_geometry import METRES_PER_DEGREE, OFFSET_METRES, offsetSharedPaths


# Express test streets in metres near Winnipeg so the expected side is easy to check.
EAST = METRES_PER_DEGREE * cos(radians(50))


def path(*points):
    return {"coordinates": [{"longitude": -97 + x / EAST, "latitude": 50 + y / METRES_PER_DEGREE}
                            for x, y in points], "stops": [{"code": "123"}]}


class RouteGeometryTests(unittest.TestCase):
    def test_opposite_sides_and_fixed_junctions(self):
        a, b = (0, 0), (100, 0)
        routes = [path((-20, 5), a, b, (130, 10)), path(b, a)]
        original = deepcopy(routes)
        offsetSharedPaths(routes)
        for i, sign in enumerate((-1, 1)):
            points = routes[i]["coordinates"]
            for p in original[i]["coordinates"]:
                self.assertIn(p, points)
            self.assertEqual(routes[i]["stops"], original[i]["stops"])
            self.assertAlmostEqual((points[2]["latitude"] - 50) * METRES_PER_DEGREE,
                                   sign * OFFSET_METRES, places=5)

    def test_crossings_and_divided_streets(self):
        for other in [path((100, 6), (0, 6)), path((50, 20), (50, 0), (50, -20)),
                      path((0, 0), (50, 0), (100, 0))]:
            routes = [path((0, 0), (50, 0), (100, 0)), other]
            original = deepcopy(routes)
            offsetSharedPaths(routes)
            self.assertEqual(routes, original)

    def test_turn_and_duplicate_point(self):
        street = [(0, 0), (0, 0), (0, 100), (100, 100)]
        routes = [path(*street), path(*reversed(street))]
        offsetSharedPaths(routes)
        # North to east turns right. The inside corner should move southeast.
        corner = routes[0]["coordinates"][3]
        dx = (corner["longitude"] + 97) * EAST
        dy = (corner["latitude"] - 50) * METRES_PER_DEGREE - 100
        self.assertGreater(dx, 0)
        self.assertLess(dy, 0)
        self.assertAlmostEqual(hypot(dx, dy), OFFSET_METRES, places=5)
