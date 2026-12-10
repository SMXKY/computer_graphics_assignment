"""Clipping (notes Unit 2, Part II: 2-D viewing).

A window is written (xmin, ymin, xmax, ymax).
Region code bits, as in the assignment's test cases (TOP BOTTOM RIGHT LEFT):
    1000 = top   0100 = bottom   0010 = right   0001 = left
"""

LEFT = 1      # 0001
RIGHT = 2     # 0010
BOTTOM = 4    # 0100
TOP = 8       # 1000


def code_str(code):
    return format(code, "04b")


# ---------------------------------------------------------------- point clipping

def clip_point(x, y, window):
    """Keep a point (e.g. a chart marker) only if it is inside the window."""
    (xmin, ymin, xmax, ymax) = window
    return xmin <= x <= xmax and ymin <= y <= ymax


# ---------------------------------------------------------------- Cohen-Sutherland line clipping

def region_code(x, y, window):
    (xmin, ymin, xmax, ymax) = window
    code = 0
    if x < xmin:
        code = code | LEFT
    elif x > xmax:
        code = code | RIGHT
    if y < ymin:
        code = code | BOTTOM
    elif y > ymax:
        code = code | TOP
    return code


def cohen_sutherland(x1, y1, x2, y2, window, show_steps=False):
    """Returns the clipped segment (x1, y1, x2, y2), or None if it is rejected."""
    (xmin, ymin, xmax, ymax) = window
    while True:
        code1 = region_code(x1, y1, window)
        code2 = region_code(x2, y2, window)
        if show_steps:
            print(f"  ({x1:g}, {y1:g}) code {code_str(code1)}   ({x2:g}, {y2:g}) code {code_str(code2)}")

        if code1 | code2 == 0:                 # OR = 0000: both inside -> trivially accept
            if show_steps:
                print(f"  OR = 0000 -> accept")
            return (x1, y1, x2, y2)
        if code1 & code2 != 0:                 # AND != 0000: both on the same outside side
            if show_steps:
                print(f"  AND = {code_str(code1 & code2)} -> trivially reject")
            return None

        # Otherwise clip the endpoint that is outside, against the first window edge whose
        # bit is set, reading the bits in the order Left, Right, Bottom, Top (notes p.26)
        outside = code1 if code1 != 0 else code2
        if outside & LEFT:
            x = xmin
            y = y1 + (y2 - y1) / (x2 - x1) * (xmin - x1)       # IY = slope*(xmin - x1) + y1
            edge = "left"
        elif outside & RIGHT:
            x = xmax
            y = y1 + (y2 - y1) / (x2 - x1) * (xmax - x1)       # IY = slope*(xmax - x1) + y1
            edge = "right"
        elif outside & BOTTOM:
            y = ymin
            x = x1 if x1 == x2 else x1 + (ymin - y1) / ((y2 - y1) / (x2 - x1))   # IX = x1 + (ymin - y1)/slope
            edge = "bottom"
        else:
            y = ymax
            x = x1 if x1 == x2 else x1 + (ymax - y1) / ((y2 - y1) / (x2 - x1))   # IX = x1 + (ymax - y1)/slope
            edge = "top"
        if show_steps:
            print(f"  AND = 0000, not inside -> clip against the {edge} edge at ({x:g}, {y:g})")

        if outside == code1:
            x1, y1 = x, y
        else:
            x2, y2 = x, y


# ---------------------------------------------------------------- Sutherland-Hodgman polygon clipping

def is_inside(point, edge, window):
    (x, y) = point
    (xmin, ymin, xmax, ymax) = window
    if edge == "left":
        return x >= xmin
    if edge == "right":
        return x <= xmax
    if edge == "bottom":
        return y >= ymin
    return y <= ymax                            # top


def intersection(p1, p2, edge, window):
    """Where the polygon edge p1-p2 crosses a window edge (formulas from notes p.28-29)."""
    (x1, y1) = p1
    (x2, y2) = p2
    (xmin, ymin, xmax, ymax) = window
    if edge in ("left", "right"):
        x_edge = xmin if edge == "left" else xmax
        slope = (y2 - y1) / (x2 - x1)
        return (x_edge, slope * (x_edge - x1) + y1)
    y_edge = ymin if edge == "bottom" else ymax
    if x1 == x2:                                # vertical edge: x does not change
        return (x1, y_edge)
    slope = (y2 - y1) / (x2 - x1)
    return (x1 + (y_edge - y1) / slope, y_edge)


def clip_against_edge(polygon, edge, window):
    """One pass of Sutherland-Hodgman. For each polygon edge s -> p (notes p.28, four types):
       1. inside  -> inside  : add p
       2. inside  -> outside : add the intersection
       3. outside -> outside : add nothing
       4. outside -> inside  : add the intersection, then p"""
    output = []
    n = len(polygon)
    for i in range(n):
        s = polygon[i - 1]          # previous vertex (for i = 0 this is the last vertex)
        p = polygon[i]
        if is_inside(p, edge, window):
            if is_inside(s, edge, window):
                output.append(p)                                       # case 1
            else:
                output.append(intersection(s, p, edge, window))        # case 4
                output.append(p)
        elif is_inside(s, edge, window):
            output.append(intersection(s, p, edge, window))            # case 2
        # case 3: nothing
    return output


def sutherland_hodgman(polygon, window, show_steps=False):
    """Clip against left, top, right, bottom in turn (the order of the notes' figures a-d)."""
    for edge in ["left", "top", "right", "bottom"]:
        polygon = clip_against_edge(polygon, edge, window)
        if show_steps:
            print(f"  after {edge:6}: " + " ".join(f"({x:.2f}, {y:.2f})" for (x, y) in polygon))
        if not polygon:
            break
    return polygon


# ---------------------------------------------------------------- window-to-viewport

def window_to_viewport(x, y, window, viewport):
    """Map a world point in the window to the same relative place in the viewport:
       xv = xvmin + (xw - xwmin) * sx,   sx = (xvmax - xvmin) / (xwmax - xwmin)
       yv = yvmin + (yw - ywmin) * sy,   sy = (yvmax - yvmin) / (ywmax - ywmin)"""
    (xwmin, ywmin, xwmax, ywmax) = window
    (xvmin, yvmin, xvmax, yvmax) = viewport
    sx = (xvmax - xvmin) / (xwmax - xwmin)
    sy = (yvmax - yvmin) / (ywmax - ywmin)
    return (xvmin + (x - xwmin) * sx, yvmin + (y - ywmin) * sy)


def window_to_viewport_matrix(window, viewport):
    """The same mapping as one Task 4 composite matrix: T(xvmin, yvmin) . S(sx, sy) . T(-xwmin, -ywmin)"""
    from toolkit.transform import translate, scale, compose
    (xwmin, ywmin, xwmax, ywmax) = window
    (xvmin, yvmin, xvmax, yvmax) = viewport
    sx = (xvmax - xvmin) / (xwmax - xwmin)
    sy = (yvmax - yvmin) / (ywmax - ywmin)
    return compose(translate(xvmin, yvmin), scale(sx, sy), translate(-xwmin, -ywmin))
