"""Tests for toolkit/canvas.py.

What these prove:
  1. Our y goes UP: set_pixel(0, 0) lands in the bottom-left corner.
  2. Pixels outside the image are ignored: no crash, and nothing appears
     on the opposite side (Pillow wraps negative indexes otherwise).

Run from the project folder:   python -m unittest tests.test_canvas -v
"""

import unittest

from toolkit.canvas import Canvas, RED, WHITE


def all_pixels(canvas):
    """Every pixel colour in the image, read with Pillow's own (top-down) coordinates."""
    return [canvas.img.getpixel((x, row))
            for row in range(canvas.height)
            for x in range(canvas.width)]


class TestCanvas(unittest.TestCase):

    def test_new_canvas_is_background(self):
        c = Canvas(5, 3)
        self.assertTrue(all(p == WHITE for p in all_pixels(c)))

    def test_origin_is_bottom_left(self):
        c = Canvas(5, 3)
        c.set_pixel(0, 0, RED)
        self.assertEqual(c.img.getpixel((0, 2)), RED)   # Pillow: column 0, last row

    def test_top_right_corner(self):
        c = Canvas(5, 3)
        c.set_pixel(4, 2, RED)                          # our last column, top row
        self.assertEqual(c.img.getpixel((4, 0)), RED)   # Pillow: column 4, row 0

    def test_outside_is_ignored(self):
        bad = [(10, 10), (5, 0), (0, 3), (-1, 0), (0, -1)]
        for x, y in bad:
            with self.subTest(pixel=(x, y)):            # reports which one failed
                c = Canvas(5, 3)
                c.set_pixel(x, y, RED)                  # must not crash...
                self.assertTrue(all(p == WHITE for p in all_pixels(c)),
                                f"set_pixel{(x, y)} changed a pixel")  # ...or draw


if __name__ == "__main__":
    unittest.main()
