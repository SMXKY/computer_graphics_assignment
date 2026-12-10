"""Task 2: ellipses.   Run:  python -m tasks.task2

Outputs (in output/):
  task2_test_case.png    the sheet's test ellipse rx=8, ry=6 (+ printed decision parameters)
  task2_ellipses.png     a few ellipses, and a circle drawn with rx = ry
  task2_circle_check.png our ellipse(r, r) in red, notes' midpoint circle in blue, side by side
  task2_atom.png         three ellipses rotated 0, 60, 120 degrees + filled nucleus
"""

import os

from toolkit.canvas import Canvas, WHITE, RED, BLUE, GREEN, BLACK, ORANGE
from toolkit.ellipse import (ellipse_points, first_quadrant, draw_ellipse, draw_circle,
                             draw_filled_circle, midpoint_circle_points)
from toolkit.transform import translate, rotate, compose, apply, apply_all


def assignment_test():
    print("Assignment test case: midpoint ellipse rx = 8, ry = 6, centre (0, 0)")
    ellipse_points(0, 0, 8, 6, show_steps=True)
    quadrant = sorted(first_quadrant(8, 6), key=lambda p: (p[0], -p[1]))
    print("First quadrant:", " ".join(f"({x},{y})" for x, y in quadrant))
    img = Canvas(20, 20, WHITE)
    draw_ellipse(10, 10, 8, 6, img)
    img.save("output/task2_test_case.png")


def ellipses():
    img = Canvas(400, 400, WHITE)
    draw_ellipse(200, 300, 180, 60, img, RED)      # wide
    draw_ellipse(90, 130, 60, 110, img, BLUE)      # tall
    draw_circle(280, 130, 100, img, GREEN)         # circle = ellipse with rx = ry
    img.save("output/task2_ellipses.png")


def circle_check():
    print("\nCircle check: is ellipse(r, r) the same as the notes' midpoint circle?")
    for r in [5, 10, 50, 100]:
        same = set(ellipse_points(0, 0, r, r)) == midpoint_circle_points(0, 0, r)
        print(f"  r = {r:3}: {'identical pixels' if same else 'DIFFERENT'}")
    img = Canvas(400, 200, WHITE)
    draw_circle(100, 100, 80, img, RED)                       # our ellipse with rx = ry
    for (x, y) in midpoint_circle_points(300, 100, 80):       # the notes' circle algorithm
        img.set_pixel(x, y, BLUE)
    img.save("output/task2_circle_check.png")


def atom():
    img = Canvas(400, 400, WHITE)
    orbit = ellipse_points(0, 0, 170, 55)            # one ellipse centred on (0, 0)
    for angle, colour in [(0, RED), (60, BLUE), (120, GREEN)]:
        # Rotate every plotted point about the origin, then move it to the centre (200, 200)
        M = compose(translate(200, 200), rotate(angle))
        for (x, y) in apply_all(M, orbit):
            img.set_pixel(round(x), round(y), colour)
        # One electron on each orbit, at the right-hand end of the ellipse before rotation.
        # It must NOT be the orbit's colour: its centre lies on the orbit line, and the seed
        # fill would think that pixel is already filled and stop at once.
        (ex, ey) = apply(M, (170, 0))
        draw_filled_circle(round(ex), round(ey), 7, img, ORANGE)
    draw_filled_circle(200, 200, 22, img, BLACK)     # nucleus: our ellipse + our seed fill
    img.save("output/task2_atom.png")


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    assignment_test()
    ellipses()
    circle_check()
    atom()
    print("Task 2 images saved in output/")
