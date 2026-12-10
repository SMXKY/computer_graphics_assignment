"""Task 4: transformations and hierarchy.   Run:  python -m tasks.task4

Prints the reflection test case, the notes' worked examples and the inverse-composite check.
Outputs (in output/):
  task4_reflection.png         a triangle, the line y = x + 1 and its mirror image
  solar/frame_00.png ... 35    36 animation frames
  task4_solar_system.gif       the same frames as one animated GIF
"""

import os

from toolkit.canvas import (Canvas, WHITE, BLACK, RED, BLUE, GREEN, YELLOW, NAVY,
                            DARK_GREY, LIGHT_GREY)
from toolkit.lines import draw_bresenham_line, DASHED
from toolkit.ellipse import draw_circle, draw_filled_circle
from toolkit.transform import (translate, rotate, scale, compose, apply, apply_all,
                               composite, inverse_composite, reflect_about_line, rounded)


def show(M):
    for row in rounded(M, 4):
        print("   ", row)


def reflection_test():
    print("Assignment test case: reflect about the line y = x + 1  (m = 1, c = 1)")
    M = reflect_about_line(1, 1)
    print("Composite T(0,c) . R(theta) . Ref_x . R(-theta) . T(0,-c) =")
    show(M)
    p = apply(M, (4, 1))
    q = apply(M, p)
    print(f"(4, 1) -> ({p[0]:.2f}, {p[1]:.2f})")
    print(f"({p[0]:.2f}, {p[1]:.2f}) -> ({q[0]:.2f}, {q[1]:.2f})   (reflecting twice gives the point back)")


def notes_examples():
    triangle = [(10, 20), (10, 10), (20, 10)]
    print("\nNotes example: rotate the triangle (10,20),(10,10),(20,10) by 30 degrees")
    print("   ", [(round(x, 2), round(y, 2)) for (x, y) in apply_all(rotate(30), triangle)])
    print("Notes example: rotate by 30, THEN translate by (5, 10):  M = T(5,10) . R(30)")
    print("   ", [(round(x, 2), round(y, 2)) for (x, y) in apply_all(compose(translate(5, 10), rotate(30)), triangle)])


def inverse_test():
    steps = [("translate", 50, 20), ("rotate", 35), ("scale", 2, 0.5), ("shear_x", 0.3)]
    print("\nInverse of a composite = inverses in REVERSE order")
    print("M = T(50,20) . R(35) . S(2,0.5) . Shx(0.3)")
    print("M^-1 = Shx(-0.3) . S(0.5,2) . R(-35) . T(-50,-20)")
    print("M . M^-1 =")
    show(compose(composite(steps), inverse_composite(steps)))


def reflection_picture():
    # World coordinates -1..19 drawn 20 pixels per unit: screen = 20 * (world + 1)
    to_screen = compose(scale(20, 20), translate(1, 1))
    img = Canvas(400, 400, WHITE)
    a = apply(to_screen, (-1, 0))
    b = apply(to_screen, (18, 19))
    draw_bresenham_line(round(a[0]), round(a[1]), round(b[0]), round(b[1]), img, BLACK, pattern=DASHED)

    triangle = [(4, 1), (9, 2), (7, 5)]
    mirror = apply_all(reflect_about_line(1, 1), triangle)
    for shape, colour in [(triangle, BLUE), (mirror, RED)]:
        pts = apply_all(to_screen, shape)
        for i in range(3):
            (x1, y1) = pts[i]
            (x2, y2) = pts[(i + 1) % 3]
            draw_bresenham_line(round(x1), round(y1), round(x2), round(y2), img, colour, width=2)
    img.save("output/task4_reflection.png")


def solar_system(frames=36):
    os.makedirs("output/solar", exist_ok=True)
    images = []
    for f in range(frames):
        img = Canvas(400, 400, NAVY)

        # Hierarchy: each body's matrix = its parent's matrix . its own motion
        sun_M = translate(200, 200)
        planet_M = compose(sun_M, rotate(10 * f), translate(130, 0))       # 1 orbit in 36 frames
        moon_M = compose(planet_M, rotate(40 * f), translate(32, 0))       # 4 orbits in 36 frames

        sun = apply(sun_M, (0, 0))
        planet = apply(planet_M, (0, 0))
        moon = apply(moon_M, (0, 0))
        sx, sy = round(sun[0]), round(sun[1])
        px, py = round(planet[0]), round(planet[1])
        mx, my = round(moon[0]), round(moon[1])

        draw_circle(sx, sy, 130, img, DARK_GREY)          # planet's orbit
        draw_circle(px, py, 32, img, DARK_GREY)           # moon's orbit
        draw_filled_circle(sx, sy, 30, img, YELLOW)       # sun
        draw_filled_circle(px, py, 14, img, BLUE)         # planet
        draw_filled_circle(mx, my, 6, img, LIGHT_GREY)    # moon

        img.save(f"output/solar/frame_{f:02d}.png")
        images.append(img.img)
        if f == 0:
            print("\nSolar system, frame 0 matrices:")
            print("  planet = T(200,200) . R(0) . T(130,0)");  show(planet_M)
            print("  moon   = planet . R(0) . T(32,0)");       show(moon_M)

    # Saving many frames as one GIF file (saving is allowed; all pixels were drawn by us)
    images[0].save("output/task4_solar_system.gif", save_all=True,
                   append_images=images[1:], duration=100, loop=0)
    print(f"{frames} frames saved in output/solar/ and output/task4_solar_system.gif")


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    reflection_test()
    notes_examples()
    inverse_test()
    reflection_picture()
    solar_system()
    print("Task 4 images saved in output/")
