"""Tests for toolkit/ellipse.py (Task 2).

What these prove:
  1. The sheet's test case rx=8, ry=6: p1 starts at -332 and the first quadrant is exactly
     (0,6) (1,6) (2,6) (3,6) (4,5) (5,5) (6,4) (7,3) (8,2) (8,1) (8,0).
  2. With rx = ry the ellipse gives EXACTLY the same pixels as the lecturer's midpoint
     circle algorithm (notes p.7-9), for every radius 1..60.
  3. Four-way symmetry and the centre offset work.

Run from the project folder:   python -m unittest tests.test_ellipse -v
"""

import io
import unittest
from contextlib import redirect_stdout

from toolkit.ellipse import ellipse_points, first_quadrant, midpoint_circle_points


class TestEllipse(unittest.TestCase):

    def test_assignment_first_quadrant(self):
        expected = [(0, 6), (1, 6), (2, 6), (3, 6), (4, 5), (5, 5), (6, 4), (7, 3),
                    (8, 2), (8, 1), (8, 0)]
        self.assertEqual(sorted(first_quadrant(8, 6), key=lambda p: (p[0], -p[1])), expected)

    def test_assignment_p1(self):
        out = io.StringIO()
        with redirect_stdout(out):
            ellipse_points(0, 0, 8, 6, show_steps=True)
        self.assertIn("= -332", out.getvalue())

    def test_circle_equals_notes_algorithm(self):
        for r in range(1, 61):
            with self.subTest(r=r):
                self.assertEqual(set(ellipse_points(0, 0, r, r)), midpoint_circle_points(0, 0, r))

    def test_four_way_symmetry(self):
        pts = set(ellipse_points(0, 0, 13, 7))
        for (x, y) in pts:
            self.assertIn((-x, y), pts)
            self.assertIn((x, -y), pts)
            self.assertIn((-x, -y), pts)

    def test_centre_offset(self):
        moved = {(x - 50, y - 40) for (x, y) in ellipse_points(50, 40, 9, 4)}
        self.assertEqual(moved, set(ellipse_points(0, 0, 9, 4)))

    def test_extreme_points(self):
        pts = set(ellipse_points(0, 0, 10, 6))
        for p in [(10, 0), (-10, 0), (0, 6), (0, -6)]:
            self.assertIn(p, pts)


if __name__ == "__main__":
    unittest.main()
