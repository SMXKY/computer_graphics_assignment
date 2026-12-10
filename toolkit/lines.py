from toolkit.canvas import Canvas, RED

SOLID = None
DASHED = "11110000"
DOTTED = "10"

def draw_line_simple(x1, y1, x2, y2, canvas:Canvas):
    m =  (y2 - y1) / (x2 - x1)

    canvas.set_pixel(x1, y1, RED)

    for x in range(x1, x2):
        y = round(y1 + m * (x - x1))

        canvas.set_pixel(x, y, RED)

    canvas.set_pixel(x2, y2, RED)

def plot_line_pixel(x, y, i, steep, canvas:Canvas, colour, pattern, width):
    # Line style: pixel number i along the line is drawn only if the
    # pattern has a "1" at that position (the pattern repeats)
    if pattern is not None and pattern[i % len(pattern)] == "0":
        return

    # Thickness: draw `width` pixels in a span PERPENDICULAR to the major axis.
    # Gentle line (x is major) -> vertical span. Steep line (y is major) -> horizontal span.
    first = -(width // 2)
    for k in range(first, first + width):
        if steep:
            canvas.set_pixel(x + k, y, colour)
        else:
            canvas.set_pixel(x, y + k, colour)

def draw_bresenham_line(x1, y1, x2, y2, canvas:Canvas, colour=RED, show_steps=False,
                        pattern=SOLID, width=1):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    sx = 1 if x2 >= x1 else -1
    sy = 1 if y2 >= y1 else -1

    x = x1
    y = y1

    if dx >= dy:
        p = 2*dy - dx
        for i in range(dx + 1):
            plot_line_pixel(x, y, i, False, canvas, colour, pattern, width)
            if show_steps:
                print(f"{x:3} {y:3} {p:4}")
            if p < 0:
                p = p + (2*dy)
            else:
                y = y + sy
                p = p + ((2*dy) - (2*dx))
            x = x + sx
    else:
        p = 2*dx - dy
        for i in range(dy + 1):
            plot_line_pixel(x, y, i, True, canvas, colour, pattern, width)
            if show_steps:
                print(f"{x:3} {y:3} {p:4}")
            if p < 0:
                p = p + (2*dx)
            else:
                x = x + sx
                p = p + ((2*dx) - (2*dy))
            y = y + sy
