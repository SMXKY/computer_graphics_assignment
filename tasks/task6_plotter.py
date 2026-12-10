"""Task 6: chart plotter built ONLY from our toolkit.
Run:  python -m tasks.task6_plotter                      (uses data/rainfall_bamenda.csv)
      python -m tasks.task6_plotter  my_data.csv         (any file with columns month,rainfall_mm)

Outputs (in output/):
  task6_chart.png          bar chart + dashed line graph + markers + axes + ticks + legend
  task6_chart_zoomed.png   same chart through a smaller window: shows the clipping at work

How each part uses the toolkit:
  data -> plot area         window-to-viewport (clip.py)
  bars                      Sutherland-Hodgman clipping + scan-line fill with a pattern (fill.py)
  line graph                Cohen-Sutherland clipping + dashed Bresenham lines (lines.py)
  point markers             point clipping + filled circles = midpoint ellipse + span seed fill
  axes, ticks, legend box   Bresenham lines (thick / dotted)
  text                      our own 5 x 7 bitmap font (text.py)
"""

import csv
import os
import sys

from toolkit.canvas import Canvas, WHITE, BLACK, RED, BLUE, LIGHT_GREY
from toolkit.lines import draw_bresenham_line, DASHED, DOTTED
from toolkit.fill import scanline_fill
from toolkit.ellipse import draw_filled_circle
from toolkit.text import draw_text, text_width
from toolkit.clip import cohen_sutherland, sutherland_hodgman, clip_point, window_to_viewport

CANVAS_W, CANVAS_H = 680, 480
PLOT_AREA = (70, 70, 520, 400)            # viewport: xmin, ymin, xmax, ymax in pixels
LEGEND = (535, 330, 672, 400)
BAR_COLOUR = BLUE
LINE_COLOUR = RED
BAR_PATTERN = "hatch"
BAR_WIDTH = 0.6                           # in months (world units)


def read_data(path):
    months = []
    values = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            months.append(row["month"].strip())
            values.append(float(row["rainfall_mm"]))
    return months, values


def to_pixel(x, y, window):
    (px, py) = window_to_viewport(x, y, window, PLOT_AREA)
    return (round(px), round(py))


def draw_grid_and_ticks(months, window, img):
    (xmin, ymin, xmax, ymax) = window
    (vx1, vy1, vx2, vy2) = PLOT_AREA
    # y ticks every 50 mm (only the values inside the window) + dotted grid lines
    for value in range(0, 1001, 50):
        if ymin <= value <= ymax:
            (_, py) = to_pixel(xmin, value, window)
            draw_bresenham_line(vx1, py, vx2, py, img, LIGHT_GREY, pattern=DOTTED)
            draw_bresenham_line(vx1 - 6, py, vx1, py, img, BLACK)
            label = str(value)
            draw_text(vx1 - 10 - text_width(label), py - 3, label, img, BLACK)
    # x ticks: one per month, at the centre of its bar
    for i, month in enumerate(months):
        centre = i + 0.5
        if xmin <= centre <= xmax:
            (px, _) = to_pixel(centre, ymin, window)
            draw_bresenham_line(px, vy1 - 6, px, vy1, img, BLACK)
            draw_text(px - text_width(month) // 2, vy1 - 20, month, img, BLACK)


def draw_bars(values, window, img):
    for i, value in enumerate(values):
        left = i + (1 - BAR_WIDTH) / 2
        right = left + BAR_WIDTH
        bar = [(left, 0), (right, 0), (right, value), (left, value)]       # world coordinates
        clipped = sutherland_hodgman(bar, window)                          # clip to the plot area
        if not clipped:
            continue
        corners = [window_to_viewport(x, y, window, PLOT_AREA) for (x, y) in clipped]
        scanline_fill(corners, img, BAR_COLOUR, pattern=BAR_PATTERN)
        pixels = [(round(x), round(y)) for (x, y) in corners]
        for k in range(len(pixels)):
            (ax, ay) = pixels[k]
            (bx, by) = pixels[(k + 1) % len(pixels)]
            draw_bresenham_line(ax, ay, bx, by, img, BAR_COLOUR)


def draw_line_graph(values, window, img):
    points = [(i + 0.5, v) for i, v in enumerate(values)]
    for k in range(len(points) - 1):
        (x1, y1) = points[k]
        (x2, y2) = points[k + 1]
        clipped = cohen_sutherland(x1, y1, x2, y2, window)                 # clip to the plot area
        if clipped:
            (ax, ay) = to_pixel(clipped[0], clipped[1], window)
            (bx, by) = to_pixel(clipped[2], clipped[3], window)
            draw_bresenham_line(ax, ay, bx, by, img, LINE_COLOUR, pattern=DASHED, width=2)
    for (x, y) in points:
        if clip_point(x, y, window):                                       # markers: point clipping
            (px, py) = to_pixel(x, y, window)
            draw_filled_circle(px, py, 4, img, BLACK)


def draw_axes(img):
    (vx1, vy1, vx2, vy2) = PLOT_AREA
    draw_bresenham_line(vx1, vy1, vx2, vy1, img, BLACK, width=2)   # x axis
    draw_bresenham_line(vx1, vy1, vx1, vy2, img, BLACK, width=2)   # y axis


def draw_legend(img):
    (lx1, ly1, lx2, ly2) = LEGEND
    for (ax, ay, bx, by) in [(lx1, ly1, lx2, ly1), (lx2, ly1, lx2, ly2),
                             (lx2, ly2, lx1, ly2), (lx1, ly2, lx1, ly1)]:
        draw_bresenham_line(ax, ay, bx, by, img, BLACK)
    draw_text(lx1 + 8, ly2 - 14, "LEGEND", img, BLACK)
    # bar sample: a small pattern-filled square
    sample = [(lx1 + 8, ly1 + 30), (lx1 + 24, ly1 + 30), (lx1 + 24, ly1 + 42), (lx1 + 8, ly1 + 42)]
    scanline_fill(sample, img, BAR_COLOUR, pattern=BAR_PATTERN)
    draw_text(lx1 + 30, ly1 + 33, "RAINFALL BAR", img, BLACK)
    # line sample: dashed line with a marker
    draw_bresenham_line(lx1 + 6, ly1 + 14, lx1 + 26, ly1 + 14, img, LINE_COLOUR, pattern=DASHED, width=2)
    draw_filled_circle(lx1 + 16, ly1 + 14, 4, img, BLACK)
    draw_text(lx1 + 30, ly1 + 11, "RAINFALL LINE", img, BLACK)


def plot(months, values, window, title, filename):
    img = Canvas(CANVAS_W, CANVAS_H, WHITE)
    draw_grid_and_ticks(months, window, img)
    draw_bars(values, window, img)
    draw_line_graph(values, window, img)
    draw_axes(img)
    draw_legend(img)
    (vx1, vy1, vx2, vy2) = PLOT_AREA
    draw_text((CANVAS_W - text_width(title, 2)) // 2, CANVAS_H - 30, title, img, BLACK, size=2)
    draw_text(vx1 - 30, vy2 + 12, "MM", img, BLACK)
    draw_text((vx1 + vx2) // 2 - text_width("MONTH") // 2, vy1 - 40, "MONTH", img, BLACK)
    img.save(filename)
    print("saved", filename)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/rainfall_bamenda.csv"
    months, values = read_data(path)
    print("Data:", ", ".join(f"{m} {v:g}" for m, v in zip(months, values)))
    os.makedirs("output", exist_ok=True)

    top = 50 * (int(max(values)) // 50 + 1)          # round the highest value up to the next 50
    full_window = (0, 0, len(values), top)
    print("Window (world):", full_window, "-> viewport (pixels):", PLOT_AREA)
    plot(months, values, full_window, "MONTHLY RAINFALL IN BAMENDA", "output/task6_chart.png")

    zoom_window = (4, 150, 10, 300)                  # MAY..OCT, 150..300 mm: bars and line get clipped
    print("Zoomed window (world):", zoom_window)
    plot(months, values, zoom_window, "ZOOM: MAY-OCT, 150-300 MM", "output/task6_chart_zoomed.png")
