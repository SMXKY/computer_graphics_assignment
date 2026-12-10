"""Tests for toolkit/fill.py (Task 3).

What these prove:
  1. The sheet's star test: with even-odd the central pentagon is EMPTY, with non-zero it is
     FILLED; the tips are filled with both rules; a ray from (10, 9) crosses 2 edges in the
     same direction (winding number 2).
  2. A simple rectangle is filled exactly (no missing or extra pixels).
  3. Pattern formulas: checkerboard when floor(x/4)+floor(y/4) is even, diagonal hatching.
  4. Span seed fill: fills exactly the inside of a closed outline, does not leak, goes round
     an island, and uses no recursion.

Run from the project folder:   python -m unittest tests.test_fill -v
"""

import unittest

from toolkit.canvas import Canvas, WHITE, BLACK, RED
from toolkit.lines import draw_bresenham_line
from toolkit.fill import (scanline_fill, ray_crossings, span_seed_fill, pattern_colour,
                          EVEN_ODD, NON_ZERO)

STAR = [(10, 0), (16, 18), (1, 7), (19, 7), (4, 18)]
BIG_STAR = [(x * 20, y * 20) for (x, y) in STAR]


def filled_star(rule):
    c = Canvas(400, 400, WHITE)
    scanline_fill(BIG_STAR, c, RED, rule=rule)
    return c


class TestStar(unittest.TestCase):

    def test_ray_from_centre(self):
        crossings, winding = ray_crossings(10, 9, STAR)
        self.assertEqual(len(crossings), 2)
        self.assertEqual(crossings[0][1], crossings[1][1])     # same direction
        self.assertEqual(abs(winding), 2)

    def test_even_odd_centre_empty(self):
        self.assertEqual(filled_star(EVEN_ODD).get_pixel(200, 180), WHITE)

    def test_non_zero_centre_filled(self):
        self.assertEqual(filled_star(NON_ZERO).get_pixel(200, 180), RED)

    def test_tips_filled_with_both_rules(self):
        tips = [(200, 40), (300, 320), (100, 320), (60, 150), (340, 150)]
        for rule in (EVEN_ODD, NON_ZERO):
            c = filled_star(rule)
            for (x, y) in tips:
                with self.subTest(rule=rule, point=(x, y)):
                    self.assertEqual(c.get_pixel(x, y), RED)

    def test_outside_star_stays_empty(self):
        c = filled_star(NON_ZERO)
        for (x, y) in [(10, 10), (390, 10), (200, 390), (5, 200)]:
            self.assertEqual(c.get_pixel(x, y), WHITE)


class TestScanlineFill(unittest.TestCase):

    def test_rectangle_exact(self):
        c = Canvas(20, 20, WHITE)
        scanline_fill([(2, 3), (8, 3), (8, 7), (2, 7)], c, RED)
        filled = {(x, y) for x in range(20) for y in range(20) if c.get_pixel(x, y) == RED}
        # bottom edge included, top edge excluded (half-open rule ymin <= y < ymax)
        self.assertEqual(filled, {(x, y) for x in range(2, 9) for y in range(3, 7)})

    def test_float_vertices(self):
        # Clipped polygons (Task 5/6) have decimal vertices; must not crash and must fill
        c = Canvas(20, 20, WHITE)
        scanline_fill([(2.5, 2.5), (10.2, 2.5), (6.0, 9.7)], c, RED)
        self.assertEqual(c.get_pixel(6, 5), RED)


class TestPatterns(unittest.TestCase):

    def test_checkerboard_formula(self):
        self.assertEqual(pattern_colour(0, 0, "checkerboard", RED), RED)    # 0 + 0 even
        self.assertEqual(pattern_colour(4, 0, "checkerboard", RED), None)   # 1 + 0 odd
        self.assertEqual(pattern_colour(4, 4, "checkerboard", RED), RED)    # 1 + 1 even
        self.assertEqual(pattern_colour(3, 3, "checkerboard", RED), RED)    # same 4x4 square as (0,0)

    def test_hatch_is_diagonal(self):
        # Moving one right and one up stays on the same hatch line
        for (x, y) in [(0, 0), (5, 3), (10, 1)]:
            self.assertEqual(pattern_colour(x, y, "hatch", RED), pattern_colour(x + 1, y + 1, "hatch", RED))

    def test_solid(self):
        self.assertEqual(pattern_colour(7, 3, "solid", RED), RED)


class TestSpanSeedFill(unittest.TestCase):

    def box(self):
        c = Canvas(30, 30, WHITE)
        for (a, b) in [((5, 5), (20, 5)), ((20, 5), (20, 20)), ((20, 20), (5, 20)), ((5, 20), (5, 5))]:
            draw_bresenham_line(a[0], a[1], b[0], b[1], c, BLACK)
        return c

    def test_fills_inside_only(self):
        c = self.box()
        span_seed_fill(10, 10, RED, BLACK, c)
        for x in range(30):
            for y in range(30):
                inside = 5 < x < 20 and 5 < y < 20
                on_border = (x in (5, 20) and 5 <= y <= 20) or (y in (5, 20) and 5 <= x <= 20)
                expected = RED if inside else (BLACK if on_border else WHITE)
                self.assertEqual(c.get_pixel(x, y), expected, (x, y))

    def test_goes_round_an_island(self):
        c = self.box()
        c.set_pixel(12, 12, BLACK)                 # a one-pixel island
        span_seed_fill(7, 7, RED, BLACK, c)
        self.assertEqual(c.get_pixel(12, 12), BLACK)
        self.assertEqual(c.get_pixel(13, 12), RED)

    def test_one_span_per_row(self):
        c = self.box()
        spans, biggest = span_seed_fill(10, 10, RED, BLACK, c)
        self.assertEqual(spans, 14)                # rows 6..19 inside the box, one run each
        self.assertLessEqual(biggest, 3)           # only a few seeds stored at a time


if __name__ == "__main__":
    unittest.main()
