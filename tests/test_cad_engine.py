import unittest
import math

from medex_engineering.cad_engine import (
    cuboid, cylinder, distance,
    bounding_box, tolerance, dispatch
)


class CADTests(unittest.TestCase):

    def test_cuboid_volume(self):
        self.assertEqual(
            cuboid(2,3,4)["volume"], 24
        )

    def test_cuboid_surface(self):
        self.assertEqual(
            cuboid(2,3,4)["surface_area"], 52
        )

    def test_cuboid_diagonal(self):
        self.assertAlmostEqual(
            cuboid(2,3,4)["diagonal"],
            math.sqrt(29)
        )

    def test_cylinder_volume(self):
        self.assertAlmostEqual(
            cylinder(2,5)["volume"],
            20*math.pi
        )

    def test_cylinder_surface(self):
        self.assertAlmostEqual(
            cylinder(2,5)["surface_area"],
            28*math.pi
        )

    def test_distance(self):
        self.assertEqual(
            distance([0,0,0],[3,4,0])["distance"],
            5
        )

    def test_bounding_box(self):
        result = bounding_box([
            [-1,-2,-3],
            [2,3,4]
        ])
        self.assertEqual(
            result["dimensions"], [3,5,7]
        )
        self.assertEqual(result["volume"], 105)

    def test_tolerance_pass(self):
        self.assertTrue(
            tolerance(100.1,100,0.2)["within_tolerance"]
        )

    def test_tolerance_fail(self):
        self.assertFalse(
            tolerance(101,100,0.2)["within_tolerance"]
        )

    def test_negative_dimension(self):
        with self.assertRaises(ValueError):
            cuboid(-1,2,3)

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            cylinder(float("inf"),5)

    def test_invalid_point(self):
        with self.assertRaises(ValueError):
            distance([1,2],[3,4,5])

    def test_empty_geometry(self):
        with self.assertRaises(ValueError):
            bounding_box([])

    def test_dispatch(self):
        self.assertTrue(
            dispatch("cuboid", {
                "length":2,
                "width":3,
                "height":4
            })["success"]
        )

    def test_unknown_operation(self):
        self.assertFalse(
            dispatch("unknown", {})["success"]
        )
