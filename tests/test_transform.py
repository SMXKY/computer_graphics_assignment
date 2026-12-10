"""Tests for toolkit/transform.py (Task 4).

What these prove:
  1. The sheet's test: reflecting (4, 1) about y = x + 1 gives (0, 5), and back to (4, 1);
     the composite matrix is [[0, 1, -1], [1, 0, 1], [0, 0, 1]].
  2. The notes' worked examples (Unit 2): translation, 30-degree rotation, scaling, and
     "rotate then translate" give the numbers printed in the notes.
  3. Order matters (A.B != B.A), and the inverse of a composite (reverse order of inverses)
     multiplied by the composite gives the identity.
  4. Shear formulas.

Run from the project folder:   python -m unittest tests.test_transform -v
"""

import unittest

from toolkit.transform import (identity, translate, rotate, scale, shear_x, shear_y, reflect_x,
                               multiply, compose, apply, apply_all, composite, inverse_composite,
                               reflect_about_line)

TRIANGLE = [(10, 20), (10, 10), (20, 10)]


class TestTransform(unittest.TestCase):

    def assertPointsAlmostEqual(self, got, expected, places=2):
        for (gx, gy), (ex, ey) in zip(got, expected):
            self.assertAlmostEqual(gx, ex, places=places)
            self.assertAlmostEqual(gy, ey, places=places)

    def assertMatrixAlmostEqual(self, A, B):
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(A[i][j], B[i][j], places=9)

    # ---- the assignment's test case
    def test_reflection_point(self):
        M = reflect_about_line(1, 1)
        self.assertPointsAlmostEqual([apply(M, (4, 1))], [(0, 5)], places=9)
        self.assertPointsAlmostEqual([apply(M, (0, 5))], [(4, 1)], places=9)

    def test_reflection_matrix(self):
        self.assertMatrixAlmostEqual(reflect_about_line(1, 1), [[0, 1, -1], [1, 0, 1], [0, 0, 1]])

    def test_reflect_about_x_axis_line(self):
        # y = 0x + 0 is the x axis -> same as Ref_x
        self.assertMatrixAlmostEqual(reflect_about_line(0, 0), reflect_x())

    # ---- the notes' worked examples
    def test_notes_translation(self):
        self.assertPointsAlmostEqual(apply_all(translate(5, 10), TRIANGLE), [(15, 30), (15, 20), (25, 20)])

    def test_notes_rotation_30(self):
        self.assertPointsAlmostEqual(apply_all(rotate(30), TRIANGLE),
                                     [(-1.34, 22.32), (3.66, 13.66), (12.32, 18.66)])

    def test_notes_scaling(self):
        self.assertPointsAlmostEqual(apply_all(scale(2, 1.5), TRIANGLE), [(20, 30), (20, 15), (40, 15)])

    def test_notes_rotate_then_translate(self):
        M = compose(translate(5, 10), rotate(30))      # notes: M = A . B, B (rotation) first
        self.assertPointsAlmostEqual(apply_all(M, TRIANGLE),
                                     [(3.66, 32.32), (8.66, 23.66), (17.32, 28.66)])

    # ---- composites
    def test_order_matters(self):
        A = multiply(translate(5, 10), rotate(30))
        B = multiply(rotate(30), translate(5, 10))
        self.assertNotAlmostEqual(A[0][2], B[0][2])

    def test_inverse_of_composite(self):
        steps = [("translate", 50, 20), ("rotate", 35), ("scale", 2, 0.5),
                 ("shear_x", 0.3), ("shear_y", -0.7)]
        self.assertMatrixAlmostEqual(compose(composite(steps), inverse_composite(steps)), identity())
        self.assertMatrixAlmostEqual(compose(inverse_composite(steps), composite(steps)), identity())

    def test_successive_rotations_add(self):
        self.assertMatrixAlmostEqual(multiply(rotate(20), rotate(40)), rotate(60))

    def test_shear(self):
        self.assertPointsAlmostEqual([apply(shear_x(2), (1, 3))], [(7, 3)])
        self.assertPointsAlmostEqual([apply(shear_y(2), (1, 3))], [(1, 5)])


if __name__ == "__main__":
    unittest.main()
