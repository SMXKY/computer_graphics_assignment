"""Tests for toolkit/lines.py (Task 1.2: Bresenham in all eight octants).

What these prove:
  1. The assignment's test case (5,5)->(17,12) gives EXACTLY the pixels on the sheet.
  2. Every one of the 8 octants (4 directions x gentle/steep) draws a proper line:
     right length, ends on the target, and no gaps (each pixel touches the previous).
  3. Drawing a line backwards covers the same pixels as forwards.
  4. Special lines: a single point, horizontal, vertical, 45 degrees.

Run from the project folder:   python -m unittest tests.test_lines -v
"""

import unittest

from toolkit.canvas import Canvas, WHITE
from toolkit.lines import draw_bresenham_line


def drawn_pixels(x1, y1, x2, y2, size=40, offset=20, **style):
    """Draw one line on a blank canvas and return the set of coloured (x, y) pixels,
    in OUR y-up coordinates. `offset` moves the line into the middle of the canvas
    so lines going left/down stay on the image. `style` = pattern=..., width=..."""
    c = Canvas(size, size, WHITE)
    draw_bresenham_line(x1 + offset, y1 + offset, x2 + offset, y2 + offset, c, **style)
    pixels = set()
    for x in range(size):
        for y in range(size):
            if c.img.getpixel((x, size - 1 - y)) != WHITE:
                pixels.add((x - offset, y - offset))
    return pixels


class TestBresenham(unittest.TestCase):

    def test_assignment_case(self):
        expected = {(5, 5), (6, 6), (7, 6), (8, 7), (9, 7), (10, 8), (11, 9),
                    (12, 9), (13, 10), (14, 10), (15, 11), (16, 11), (17, 12)}
        self.assertEqual(drawn_pixels(5, 5, 17, 12, offset=0), expected)

    def test_all_eight_octants(self):
        # End points around the start (0,0): one per octant
        ends = [(9, 4), (4, 9),        # right-up gentle,  right-up steep
                (-4, 9), (-9, 4),      # left-up steep,    left-up gentle
                (-9, -4), (-4, -9),    # left-down gentle, left-down steep
                (4, -9), (9, -4)]      # right-down steep, right-down gentle
        for ex, ey in ends:
            with self.subTest(end=(ex, ey)):
                pts = drawn_pixels(0, 0, ex, ey)
                self.assertIn((0, 0), pts)                                  # start
                self.assertIn((ex, ey), pts)                                # end
                self.assertEqual(len(pts), max(abs(ex), abs(ey)) + 1)       # length
                # No gaps: on the long axis, exactly one pixel per step
                long_axis = 0 if abs(ex) >= abs(ey) else 1
                self.assertEqual(len({p[long_axis] for p in pts}), len(pts))

    def test_backwards_same_pixels(self):
        # (0,0)->(7,3) never has p exactly 0, so both directions must agree
        self.assertEqual(drawn_pixels(0, 0, 7, 3), drawn_pixels(7, 3, 0, 0))

    def test_special_lines(self):
        self.assertEqual(drawn_pixels(2, 2, 2, 2), {(2, 2)})                      # point
        self.assertEqual(drawn_pixels(0, 0, 3, 0), {(0, 0), (1, 0), (2, 0), (3, 0)})  # horizontal
        self.assertEqual(drawn_pixels(0, 0, 0, -2), {(0, 0), (0, -1), (0, -2)})   # vertical, down
        self.assertEqual(drawn_pixels(0, 0, 3, 3), {(0, 0), (1, 1), (2, 2), (3, 3)})  # 45 degrees


class TestLineStyles(unittest.TestCase):
    """Task 1.3: bit-pattern dashes and thick lines."""

    def test_dashed_pattern(self):
        # "11110000": 4 pixels on, 4 off, repeating -> x = 0..3 and 8..11 on a 0..15 line
        pts = drawn_pixels(0, 0, 15, 0, pattern="11110000")
        self.assertEqual(sorted(x for x, y in pts), [0, 1, 2, 3, 8, 9, 10, 11])

    def test_dotted_pattern(self):
        pts = drawn_pixels(0, 0, 0, 6, pattern="10")          # vertical, every other pixel
        self.assertEqual(sorted(y for x, y in pts), [0, 2, 4, 6])

    def test_thick_gentle_line_uses_vertical_spans(self):
        pts = drawn_pixels(0, 0, 5, 0, width=3)
        self.assertEqual(pts, {(x, y) for x in range(6) for y in (-1, 0, 1)})

    def test_thick_steep_line_uses_horizontal_spans(self):
        pts = drawn_pixels(0, 0, 0, 5, width=3)
        self.assertEqual(pts, {(x, y) for x in (-1, 0, 1) for y in range(6)})

    def test_width_one_is_the_plain_line(self):
        self.assertEqual(drawn_pixels(0, 0, 9, 4, width=1), drawn_pixels(0, 0, 9, 4))

    def test_thick_line_has_width_pixels_per_step(self):
        # Every column of a thick gentle line has exactly `width` pixels
        pts = drawn_pixels(0, 0, 12, 5, width=5)
        for x in range(13):
            self.assertEqual(len([p for p in pts if p[0] == x]), 5)


if __name__ == "__main__":
    unittest.main()
