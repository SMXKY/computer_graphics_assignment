"""Task 1: styled lines.   Run:  python -m tasks.task1

Outputs (in output/):
  line_assignment_test.png   the sheet's test line (5,5)->(17,12) + printed decision parameters
  line.png, line_backwards.png, line_step.png   simple checks
  task1_octants.png          one line in each of the 8 octants
  task1_styles.png           solid, dashed, dotted and thick lines
  task1_graph_paper.png      20 x 20 dotted grid with solid 3-pixel axes
"""

import os

from toolkit.canvas import Canvas, WHITE, BLACK, RED, BLUE, GREEN, GREY
from toolkit.lines import draw_bresenham_line, SOLID, DASHED, DOTTED


def assignment_test():
    img = Canvas(20, 20, WHITE)
    print("Assignment test case: Bresenham (5,5) -> (17,12)")
    print("dx = 12, dy = 7, p0 = 2*dy - dx = 2")
    print("  x   y    p")
    draw_bresenham_line(5, 5, 17, 12, img, show_steps=True)   # prints the decision parameters
    img.save("output/line_assignment_test.png")


def simple_checks():
    img = Canvas(400, 400, WHITE)
    draw_bresenham_line(0, 0, 399, 399, img)
    img.save("output/line.png")

    img = Canvas(20, 20, WHITE)
    draw_bresenham_line(17, 12, 5, 5, img)    # same line, drawn BACKWARDS
    img.save("output/line_backwards.png")

    img = Canvas(20, 20, WHITE)
    draw_bresenham_line(5, 5, 8, 17, img)     # a STEEP line
    img.save("output/line_step.png")


def octants():
    img = Canvas(400, 400, WHITE)
    ends = [(380, 280), (280, 380), (120, 380), (20, 280),
            (20, 120), (120, 20), (280, 20), (380, 120)]
    for n, (x, y) in enumerate(ends):
        colour = RED if n % 2 == 0 else BLUE
        draw_bresenham_line(200, 200, x, y, img, colour)
    img.save("output/task1_octants.png")


def styles():
    img = Canvas(400, 400, WHITE)
    # Horizontal samples
    draw_bresenham_line(20, 370, 380, 370, img, BLACK, pattern=SOLID)
    draw_bresenham_line(20, 340, 380, 340, img, BLACK, pattern=DASHED)
    draw_bresenham_line(20, 310, 380, 310, img, BLACK, pattern=DOTTED)
    draw_bresenham_line(20, 280, 380, 280, img, BLACK, width=3)
    draw_bresenham_line(20, 245, 380, 245, img, BLACK, width=7, pattern=DASHED)
    # Sloped samples: thickness must work for gentle AND steep lines
    draw_bresenham_line(20, 20, 380, 200, img, RED, width=5)                    # gentle
    draw_bresenham_line(60, 20, 160, 220, img, BLUE, width=5)                   # steep
    draw_bresenham_line(380, 20, 220, 220, img, GREEN, width=3, pattern=DASHED)  # steep, going left
    img.save("output/task1_styles.png")


def graph_paper():
    # 20 x 20 cells of 20 pixels -> grid lines at 0, 20, ..., 400 -> canvas 401 x 401
    size = 401
    cell = 20
    img = Canvas(size, size, WHITE)
    for k in range(0, size, cell):
        draw_bresenham_line(k, 0, k, size - 1, img, GREY, pattern=DOTTED)   # vertical grid line
        draw_bresenham_line(0, k, size - 1, k, img, GREY, pattern=DOTTED)   # horizontal grid line
    middle = size // 2   # 200: the axes go through the centre of the sheet
    draw_bresenham_line(0, middle, size - 1, middle, img, BLACK, width=3)   # x axis
    draw_bresenham_line(middle, 0, middle, size - 1, img, BLACK, width=3)   # y axis
    img.save("output/task1_graph_paper.png")


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    assignment_test()
    simple_checks()
    octants()
    styles()
    graph_paper()
    print("Task 1 images saved in output/")
