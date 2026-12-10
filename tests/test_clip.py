"""Tests for toolkit/clip.py (Task 5).

What these prove (window 10 <= x <= 30, 10 <= y <= 25, as on the sheet):
  1. Segment (5,15)-(35,30): codes 0001 and 1010, clipped to (10, 17.5)-(25, 25).
  2. Segment (0,0)-(8,30): codes 0101 and 1001, AND = 0001 -> trivially rejected.
  3. Triangle (15,5),(35,20),(20,30) -> the hexagon on the sheet.
  4. Point clipping, a line fully inside, vertical lines.
  5. Window-to-viewport: corners map to corners, the centre maps to the centre, and the
     formula agrees with the Task 4 matrix T . S . T.

Run from the project folder:   python -m unittest tests.test_clip -v
"""

import unittest

from toolkit.clip import (region_code, code_str, cohen_sutherland, sutherland_hodgman, clip_point,
                          window_to_viewport, window_to_viewport_matrix)
from toolkit.transform import apply

W = (10, 10, 30, 25)


class TestCohenSutherland(unittest.TestCase):

    def test_codes_case_1(self):
        self.assertEqual(code_str(region_code(5, 15, W)), "0001")
        self.assertEqual(code_str(region_code(35, 30, W)), "1010")

    def test_clip_case_1(self):
        x1, y1, x2, y2 = cohen_sutherland(5, 15, 35, 30, W)
        self.assertAlmostEqual(x1, 10); self.assertAlmostEqual(y1, 17.5)
        self.assertAlmostEqual(x2, 25); self.assertAlmostEqual(y2, 25)

    def test_codes_case_2(self):
        self.assertEqual(code_str(region_code(0, 0, W)), "0101")
        self.assertEqual(code_str(region_code(8, 30, W)), "1001")
        self.assertEqual(code_str(region_code(0, 0, W) & region_code(8, 30, W)), "0001")

    def test_reject_case_2(self):
        self.assertIsNone(cohen_sutherland(0, 0, 8, 30, W))

    def test_inside_accepted_unchanged(self):
        self.assertEqual(cohen_sutherland(12, 12, 28, 20, W), (12, 12, 28, 20))

    def test_vertical_line(self):
        self.assertEqual(cohen_sutherland(20, 0, 20, 40, W), (20, 10, 20, 25))

    def test_crosses_corner_region_but_outside(self):
        # Codes 0001 and 1000 (AND = 0) but the line misses the window
        self.assertIsNone(cohen_sutherland(0, 24, 12, 40, W))


class TestSutherlandHodgman(unittest.TestCase):

    def test_triangle_to_hexagon(self):
        result = sutherland_hodgman([(15, 5), (35, 20), (20, 30)], W)
        expected = [(19, 25), (16, 10), (21.67, 10), (30, 16.25), (30, 23.33), (27.5, 25)]
        self.assertEqual(len(result), 6)
        got = sorted((round(x, 2), round(y, 2)) for (x, y) in result)
        self.assertEqual(got, sorted(expected))

    def test_polygon_inside_unchanged(self):
        square = [(12, 12), (20, 12), (20, 20), (12, 20)]
        self.assertEqual(sorted(sutherland_hodgman(square, W)), sorted(square))

    def test_polygon_outside_disappears(self):
        self.assertEqual(sutherland_hodgman([(40, 40), (50, 40), (45, 50)], W), [])


class TestPointAndViewport(unittest.TestCase):

    def test_point_clipping(self):
        self.assertTrue(clip_point(10, 25, W))          # on the border counts as inside
        self.assertTrue(clip_point(20, 15, W))
        self.assertFalse(clip_point(9.9, 15, W))
        self.assertFalse(clip_point(20, 26, W))

    def test_window_to_viewport(self):
        V = (100, 50, 500, 350)
        self.assertEqual(window_to_viewport(10, 10, W, V), (100, 50))
        self.assertEqual(window_to_viewport(30, 25, W, V), (500, 350))
        self.assertEqual(window_to_viewport(20, 17.5, W, V), (300, 200))   # centre -> centre

    def test_matrix_version_agrees(self):
        V = (410, 57, 789, 342)
        M = window_to_viewport_matrix(W, V)
        for p in [(10, 10), (30, 25), (17, 21), (5, 40)]:
            a = window_to_viewport(p[0], p[1], W, V)
            b = apply(M, p)
            self.assertAlmostEqual(a[0], b[0]); self.assertAlmostEqual(a[1], b[1])


if __name__ == "__main__":
    unittest.main()
