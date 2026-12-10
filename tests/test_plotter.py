"""Tests for Task 6 (the chart plotter) and toolkit/text.py.

What these prove:
  1. The data file is read correctly (12 months, the right values).
  2. Our bitmap font draws the right pixels, with y going up.
  3. The plotter writes the chart image, and nothing is drawn OUTSIDE the plot area by the
     bars/line (everything is clipped), in both the full and the zoomed window.

Run from the project folder:   python -m unittest tests.test_plotter -v
"""

import os
import tempfile
import unittest

from toolkit.canvas import Canvas, WHITE, BLACK, BLUE, RED
from toolkit.text import draw_text, text_width
from tasks import task6_plotter as plotter


class TestData(unittest.TestCase):

    def test_read_data(self):
        months, values = plotter.read_data("data/rainfall_bamenda.csv")
        self.assertEqual(len(months), 12)
        self.assertEqual(months[0], "JAN")
        self.assertEqual(values[7], 340)


class TestText(unittest.TestCase):

    def test_letter_I(self):
        c = Canvas(10, 10, WHITE)
        draw_text(0, 0, "I", c, BLACK)
        # Bottom row of "I" is " ### " -> x = 1, 2, 3 at y = 0; top row the same at y = 6
        self.assertEqual([x for x in range(5) if c.get_pixel(x, 0) == BLACK], [1, 2, 3])
        self.assertEqual([x for x in range(5) if c.get_pixel(x, 6) == BLACK], [1, 2, 3])
        self.assertEqual([x for x in range(5) if c.get_pixel(x, 3) == BLACK], [2])

    def test_width(self):
        self.assertEqual(text_width("ABC"), 17)


class TestPlotter(unittest.TestCase):

    def check_clipped(self, window):
        months, values = plotter.read_data("data/rainfall_bamenda.csv")
        path = os.path.join(tempfile.mkdtemp(), "chart.png")
        plotter.plot(months, values, window, "TEST", path)
        self.assertTrue(os.path.exists(path))

        # Draw ONLY the bars and the line on an empty canvas: nothing may leave the plot area
        c = Canvas(plotter.CANVAS_W, plotter.CANVAS_H, WHITE)
        plotter.draw_bars(values, window, c)
        plotter.draw_line_graph(values, window, c)
        (vx1, vy1, vx2, vy2) = plotter.PLOT_AREA
        margin = 4   # the 2-pixel dashed line and the 4-pixel marker radius may touch the border
        for x in range(c.width):
            for y in range(c.height):
                if c.get_pixel(x, y) != WHITE:
                    self.assertTrue(vx1 - margin <= x <= vx2 + margin and vy1 - margin <= y <= vy2 + margin,
                                    f"pixel ({x}, {y}) is outside the plot area")

    def test_full_chart_stays_in_plot_area(self):
        self.check_clipped((0, 0, 12, 350))

    def test_zoomed_chart_is_clipped(self):
        self.check_clipped((4, 150, 10, 300))


if __name__ == "__main__":
    unittest.main()
