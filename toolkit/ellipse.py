from toolkit.canvas import Canvas, RED


def ellipse_points(xc, yc, rx, ry, show_steps=False):
    """Midpoint ellipse algorithm (two regions, four-way symmetry).
    Returns the list of pixels of the whole ellipse centred on (xc, yc)."""
    rx2 = rx * rx
    ry2 = ry * ry

    x = 0
    y = ry
    quadrant = [(x, y)]          # points of the FIRST quadrant, centred on (0, 0)

    # Region 1: slope of the curve is between 0 and -1 -> x moves every step
    p1 = ry2 - rx2 * ry + rx2 / 4
    if show_steps:
        print(f"Region 1: p1 = ry^2 - rx^2*ry + rx^2/4 = {p1:g}")
        print("  p      next point")
    while 2 * ry2 * x < 2 * rx2 * y:
        p_old = p1
        x = x + 1
        if p1 < 0:
            p1 = p1 + 2 * ry2 * x + ry2
        else:
            y = y - 1
            p1 = p1 + 2 * ry2 * x - 2 * rx2 * y + ry2
        quadrant.append((x, y))
        if show_steps:
            print(f"{p_old:6g}   ({x},{y})")

    # Region 2: slope is steeper than -1 -> y moves every step
    p2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    if show_steps:
        print(f"Region 2: p2 = ry^2(x+1/2)^2 + rx^2(y-1)^2 - rx^2*ry^2 = {p2:g}")
        print("  p      next point")
    while y > 0:
        p_old = p2
        y = y - 1
        if p2 > 0:
            p2 = p2 - 2 * rx2 * y + rx2
        else:
            x = x + 1
            p2 = p2 + 2 * ry2 * x - 2 * rx2 * y + rx2
        quadrant.append((x, y))
        if show_steps:
            print(f"{p_old:6g}   ({x},{y})")

    # Four-way symmetry: (x, y), (-x, y), (x, -y), (-x, -y), moved to the centre
    points = []
    for (x, y) in quadrant:
        for (px, py) in [(x, y), (-x, y), (x, -y), (-x, -y)]:
            if (xc + px, yc + py) not in points:
                points.append((xc + px, yc + py))
    return points


def first_quadrant(rx, ry):
    """Only the first-quadrant points (centre (0,0)), in order. Used for the test case."""
    return [(x, y) for (x, y) in ellipse_points(0, 0, rx, ry) if x >= 0 and y >= 0]


def draw_ellipse(xc, yc, rx, ry, canvas:Canvas, colour=RED, show_steps=False):
    for (x, y) in ellipse_points(xc, yc, rx, ry, show_steps):
        canvas.set_pixel(x, y, colour)


def draw_circle(xc, yc, r, canvas:Canvas, colour=RED):
    # A circle is an ellipse with rx = ry
    draw_ellipse(xc, yc, r, r, canvas, colour)


def draw_filled_circle(xc, yc, r, canvas:Canvas, colour=RED):
    # Outline with our ellipse, then our span seed fill from the centre (boundary = same colour)
    from toolkit.fill import span_seed_fill
    draw_circle(xc, yc, r, canvas, colour)
    span_seed_fill(xc, yc, colour, colour, canvas)


def midpoint_circle_points(xc, yc, r):
    """The lecturer's midpoint CIRCLE algorithm (notes p.7-9), eight-way symmetry.
    Only used to check that our ellipse with rx = ry gives the same circle."""
    x = 0
    y = r
    p = 5 / 4 - r
    octant = [(x, y)]
    while x < y:
        x = x + 1
        if p < 0:
            p = p + 2 * x + 1
        else:
            y = y - 1
            p = p + 2 * x + 1 - 2 * y
        octant.append((x, y))

    points = set()
    for (x, y) in octant:
        for (px, py) in [(x, y), (y, x), (-x, y), (-y, x), (x, -y), (y, -x), (-x, -y), (-y, -x)]:
            points.add((xc + px, yc + py))
    return points
