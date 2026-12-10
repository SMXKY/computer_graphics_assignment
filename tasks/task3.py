"""Task 3: polygon filling with rules and patterns.   Run:  python -m tasks.task3

Outputs (in output/):
  task3_star_even_odd.png   star, even-odd rule: the central pentagon stays EMPTY
  task3_star_non_zero.png   star, non-zero rule: the central pentagon is FILLED
  task3_patterns.png        solid, checkerboard and diagonal hatching
  task3_seed_fill.png       span seed fill of a concave shape with a hole
"""

import os

from toolkit.canvas import Canvas, WHITE, BLACK, RED, BLUE, GREEN, ORANGE
from toolkit.lines import draw_bresenham_line
from toolkit.ellipse import draw_ellipse
from toolkit.fill import scanline_fill, ray_crossings, span_seed_fill, EVEN_ODD, NON_ZERO

STAR = [(10, 0), (16, 18), (1, 7), (19, 7), (4, 18)]
SCALE = 20


def draw_outline(polygon, canvas, colour=BLACK):
    n = len(polygon)
    for i in range(n):
        (x1, y1) = polygon[i]
        (x2, y2) = polygon[(i + 1) % n]
        draw_bresenham_line(x1, y1, x2, y2, canvas, colour)


def star_test():
    print("Assignment test case: five-pointed star", STAR)
    crossings, winding = ray_crossings(10, 9, STAR)
    print("Ray from the centre (10, 9) to the right crosses", len(crossings), "edges:")
    for (x, direction) in crossings:
        print(f"  at x = {x:.2f}, edge going {'UP' if direction > 0 else 'DOWN'} ({direction:+d})")
    print(f"  even-odd: {len(crossings)} crossings -> {'odd -> INSIDE' if len(crossings) % 2 else 'even -> OUTSIDE (empty)'}")
    print(f"  non-zero: winding number = {winding} -> {'INSIDE (filled)' if winding != 0 else 'OUTSIDE'}")

    big_star = [(x * SCALE, y * SCALE) for (x, y) in STAR]     # scale by 20 for display
    for rule, name in [(EVEN_ODD, "even_odd"), (NON_ZERO, "non_zero")]:
        img = Canvas(400, 400, WHITE)
        print(f"\n{rule} fill, active edge table on the centre scan line:")
        scanline_fill(big_star, img, RED, rule=rule, show_scanline=9 * SCALE)
        draw_outline(big_star, img)
        img.save(f"output/task3_star_{name}.png")


def patterns():
    img = Canvas(400, 400, WHITE)
    triangle = [(20, 220), (180, 220), (100, 380)]
    square = [(220, 220), (380, 220), (380, 380), (220, 380)]
    hexagon = [(120, 20), (280, 20), (340, 100), (280, 180), (120, 180), (60, 100)]
    scanline_fill(triangle, img, RED, pattern="solid")
    scanline_fill(square, img, BLUE, pattern="checkerboard")
    scanline_fill(hexagon, img, GREEN, pattern="hatch")
    for shape in (triangle, square, hexagon):
        draw_outline(shape, img)
    img.save("output/task3_patterns.png")


def seed_fill():
    img = Canvas(400, 400, WHITE)
    # A concave "U" shape: the fill must go round the corners
    u_shape = [(40, 40), (360, 40), (360, 360), (260, 360), (260, 160),
               (140, 160), (140, 360), (40, 360)]
    draw_outline(u_shape, img, BLACK)
    draw_ellipse(200, 100, 40, 25, img, BLACK)       # an island the fill must go round
    spans, biggest = span_seed_fill(60, 60, ORANGE, BLACK, img)
    print(f"\nSpan seed fill from (60, 60): {spans} spans filled, at most {biggest} seeds stored at once")
    img.save("output/task3_seed_fill.png")


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    star_test()
    patterns()
    seed_fill()
    print("Task 3 images saved in output/")
