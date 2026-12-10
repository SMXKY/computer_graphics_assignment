"""Task 5: clipping and viewports.   Run:  python -m tasks.task5
(The interactive version with the arrow keys is:  python -m tasks.task5_viewports)

Prints the region codes and every intermediate polygon for the sheet's test cases.
Outputs (in output/):
  task5_viewports.png   the same scene in two viewports: overview (left) and zoom window (right)
"""

import os

from toolkit.canvas import Canvas, WHITE, BLACK, RED, BLUE, GREEN, ORANGE, GREY
from toolkit.lines import draw_bresenham_line, DASHED
from toolkit.fill import scanline_fill
from toolkit.text import draw_text
from toolkit.clip import (cohen_sutherland, sutherland_hodgman, clip_point, window_to_viewport,
                          window_to_viewport_matrix)
from toolkit.transform import apply

TEST_WINDOW = (10, 10, 30, 25)

# ---- the scene, in world coordinates (0..40 x 0..40)
WORLD = (0, 0, 40, 40)
SCENE_LINES = [((5, 15), (35, 30)), ((0, 0), (8, 30)),            # the sheet's two test segments
               ((2, 38), (38, 2)), ((0, 20), (40, 20)), ((20, 0), (20, 40)),
               ((3, 3), (12, 36)), ((25, 2), (38, 15))]
SCENE_POLYGONS = [([(15, 5), (35, 20), (20, 30)], GREEN),          # the sheet's test triangle
                  ([(2, 26), (9, 26), (9, 33), (2, 33)], ORANGE)]
SCENE_MARKERS = [(12, 12), (25, 20), (35, 35), (5, 30), (18, 22), (28, 11), (33, 24)]

OVERVIEW_VIEWPORT = (10, 10, 389, 389)        # left half of an 800 x 400 picture (square, like the world)
ZOOM_VIEWPORT = (410, 57, 789, 342)           # right half, 379 x 285 = 4:3, like the 20 x 15 window


def print_test_cases():
    print(f"Window: {TEST_WINDOW[0]} <= x <= {TEST_WINDOW[2]}, {TEST_WINDOW[1]} <= y <= {TEST_WINDOW[3]}")
    print("Region code bits: TOP BOTTOM RIGHT LEFT")
    print("\nTest 1: segment (5, 15)-(35, 30)")
    print("  result:", cohen_sutherland(5, 15, 35, 30, TEST_WINDOW, show_steps=True))
    print("\nTest 2: segment (0, 0)-(8, 30)")
    print("  result:", cohen_sutherland(0, 0, 8, 30, TEST_WINDOW, show_steps=True))
    print("\nTest 3: triangle (15, 5), (35, 20), (20, 30)  (Sutherland-Hodgman)")
    result = sutherland_hodgman([(15, 5), (35, 20), (20, 30)], TEST_WINDOW, show_steps=True)
    print("  result:", " ".join(f"({x:.2f}, {y:.2f})" for (x, y) in result))
    print("\nPoint clipping: (12, 12) ->", "kept" if clip_point(12, 12, TEST_WINDOW) else "removed",
          "  (35, 35) ->", "kept" if clip_point(35, 35, TEST_WINDOW) else "removed")
    M = window_to_viewport_matrix(TEST_WINDOW, ZOOM_VIEWPORT)
    print("\nWindow-to-viewport (window corner (10, 10) and (30, 25)):")
    print("  formula:", window_to_viewport(10, 10, TEST_WINDOW, ZOOM_VIEWPORT),
          window_to_viewport(30, 25, TEST_WINDOW, ZOOM_VIEWPORT))
    print("  matrix :", apply(M, (10, 10)), apply(M, (30, 25)))


def to_pixel(point, window, viewport):
    (x, y) = window_to_viewport(point[0], point[1], window, viewport)
    return (round(x), round(y))


def draw_rectangle(x1, y1, x2, y2, canvas, colour, pattern=None):
    draw_bresenham_line(x1, y1, x2, y1, canvas, colour, pattern=pattern)
    draw_bresenham_line(x2, y1, x2, y2, canvas, colour, pattern=pattern)
    draw_bresenham_line(x2, y2, x1, y2, canvas, colour, pattern=pattern)
    draw_bresenham_line(x1, y2, x1, y1, canvas, colour, pattern=pattern)


def draw_view(window, viewport, canvas, show_window=None):
    """Draw the scene as seen through `window`, inside `viewport`.
    Everything is CLIPPED to the window first (in world coordinates), then mapped."""
    # 1. polygons: Sutherland-Hodgman, map the corners, fill with our scan-line fill
    for (polygon, colour) in SCENE_POLYGONS:
        clipped = sutherland_hodgman(polygon, window)
        if clipped:
            corners = [window_to_viewport(x, y, window, viewport) for (x, y) in clipped]
            scanline_fill(corners, canvas, colour, pattern="hatch")
            pixels = [(round(x), round(y)) for (x, y) in corners]
            for i in range(len(pixels)):
                (ax, ay) = pixels[i]
                (bx, by) = pixels[(i + 1) % len(pixels)]
                draw_bresenham_line(ax, ay, bx, by, canvas, colour)
    # 2. lines: Cohen-Sutherland, map the two ends, draw with Bresenham
    for (a, b) in SCENE_LINES:
        clipped = cohen_sutherland(a[0], a[1], b[0], b[1], window)
        if clipped:
            (x1, y1) = to_pixel((clipped[0], clipped[1]), window, viewport)
            (x2, y2) = to_pixel((clipped[2], clipped[3]), window, viewport)
            draw_bresenham_line(x1, y1, x2, y2, canvas, BLUE)
    # 3. markers: point clipping, then a small 5 x 5 square
    for (mx, my) in SCENE_MARKERS:
        if clip_point(mx, my, window):
            (px, py) = to_pixel((mx, my), window, viewport)
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    canvas.set_pixel(px + dx, py + dy, RED)
    # 4. on the overview, show where the zoom window is
    if show_window is not None:
        (xmin, ymin, xmax, ymax) = show_window
        corners = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
        for i in range(4):
            a = corners[i]
            b = corners[(i + 1) % 4]
            clipped = cohen_sutherland(a[0], a[1], b[0], b[1], window)
            if clipped:
                (x1, y1) = to_pixel((clipped[0], clipped[1]), window, viewport)
                (x2, y2) = to_pixel((clipped[2], clipped[3]), window, viewport)
                draw_bresenham_line(x1, y1, x2, y2, canvas, BLACK, pattern=DASHED, width=2)
    # 5. viewport border
    (vx1, vy1, vx2, vy2) = viewport
    draw_rectangle(vx1, vy1, vx2, vy2, canvas, GREY)


def draw_two_viewports(zoom_window):
    img = Canvas(800, 400, WHITE)
    draw_view(WORLD, OVERVIEW_VIEWPORT, img, show_window=zoom_window)
    draw_view(zoom_window, ZOOM_VIEWPORT, img)
    draw_text(20, 392 - 7, "OVERVIEW", img, BLACK)
    (xmin, ymin, xmax, ymax) = zoom_window
    draw_text(420, 352, f"ZOOM WINDOW X {xmin}-{xmax} Y {ymin}-{ymax}", img, BLACK)
    return img


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    print_test_cases()
    draw_two_viewports(TEST_WINDOW).save("output/task5_viewports.png")
    print("\nTask 5 image saved in output/")
