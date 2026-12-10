import math

from toolkit.canvas import Canvas, RED

EVEN_ODD = "even-odd"
NON_ZERO = "non-zero"


# ---------------------------------------------------------------- patterns

def pattern_colour(x, y, pattern, colour):
    """Colour of pixel (x, y) for a pattern fill, or None = leave the pixel as it is.
    The pattern is chosen from the pixel position only."""
    if pattern == "solid":
        return colour
    if pattern == "checkerboard":
        # 4 x 4 squares: draw when floor(x/4) + floor(y/4) is even
        if (x // 4 + y // 4) % 2 == 0:
            return colour
        return None
    if pattern == "hatch":
        # Diagonal lines going up to the right, 2 pixels thick, every 8 pixels
        if (x - y) % 8 < 2:
            return colour
        return None
    raise ValueError(f"unknown pattern {pattern}")


# ---------------------------------------------------------------- scan-line polygon fill

def build_edge_table(polygon):
    """Edge table: for every non-horizontal edge store
         ymin, ymax  : lowest and highest y of the edge
         x           : x at the lowest end
         inv_slope   : 1/m = how much x changes when y goes up by 1
         direction   : +1 if the edge goes UP (in polygon order), -1 if it goes DOWN
    """
    edges = []
    n = len(polygon)
    for i in range(n):
        (x1, y1) = polygon[i]
        (x2, y2) = polygon[(i + 1) % n]    # the last vertex joins back to the first
        if y1 == y2:
            continue                       # horizontal edges never cross a scan line
        if y1 < y2:
            edges.append({"ymin": y1, "ymax": y2, "x": x1,
                          "inv_slope": (x2 - x1) / (y2 - y1), "direction": +1})
        else:
            edges.append({"ymin": y2, "ymax": y1, "x": x2,
                          "inv_slope": (x1 - x2) / (y1 - y2), "direction": -1})
    return edges


def spans_on_scanline(active, rule):
    """Pairs (x_left, x_right) to fill on one scan line. `active` is sorted by x."""
    spans = []
    if rule == EVEN_ODD:
        # Inside after an odd number of crossings: fill between crossings 1-2, 3-4, ...
        for i in range(0, len(active) - 1, 2):
            spans.append((active[i]["x"], active[i + 1]["x"]))
    else:
        # Non-zero: add +1/-1 for each crossing; inside while the total is not 0
        winding = 0
        start = None
        for edge in active:
            before = winding
            winding = winding + edge["direction"]
            if before == 0 and winding != 0:
                start = edge["x"]
            elif before != 0 and winding == 0:
                spans.append((start, edge["x"]))
    return spans


def scanline_fill(polygon, canvas:Canvas, colour=RED, rule=EVEN_ODD, pattern="solid",
                  show_scanline=None):
    """Scan-line polygon fill with an edge table (ET) and active edge table (AET).
    Each edge is active for scan lines  ymin <= y < ymax  (the lower end counts, the upper
    end does not). This gives the notes' vertex rule: a vertex between an up-edge and a
    down-edge counts twice (or zero times), a vertex in the middle of a chain counts once."""
    edge_table = {}
    for edge in build_edge_table(polygon):
        first_y = math.ceil(edge["ymin"])               # first integer scan line on the edge
        if first_y >= edge["ymax"]:
            continue                                    # edge too short to meet a scan line
        edge["x"] = edge["x"] + (first_y - edge["ymin"]) * edge["inv_slope"]
        edge_table.setdefault(first_y, []).append(edge)
    if not edge_table:
        return

    active = []
    y = min(edge_table)
    last_y = max(edge["ymax"] for edges in edge_table.values() for edge in edges)
    while y < last_y:
        active = active + edge_table.get(y, [])                  # 1. new edges start here
        active = [e for e in active if y < e["ymax"]]            # 2. finished edges leave
        active.sort(key=lambda e: e["x"])                        # 3. sort crossings left to right
        if y == show_scanline:
            crossings = ", ".join(f"x={e['x']:.2f} ({'up' if e['direction'] > 0 else 'down'})"
                                  for e in active)
            print(f"  scan line y={y}: crossings {crossings}")
        for (x_left, x_right) in spans_on_scanline(active, rule):  # 4. fill the spans
            for x in range(math.ceil(x_left), math.floor(x_right) + 1):
                c = pattern_colour(x, y, pattern, colour)
                if c is not None:
                    canvas.set_pixel(x, y, c)
        for e in active:                                         # 5. move to the next line
            e["x"] = e["x"] + e["inv_slope"]
        y = y + 1


def ray_crossings(px, py, polygon):
    """Inside-outside test for ONE point: cast a ray to the right of (px, py) and list the
    edges it crosses with their direction. Returns (crossings, winding_number)."""
    crossings = []
    for edge in build_edge_table(polygon):
        if edge["ymin"] <= py < edge["ymax"]:
            x_cross = edge["x"] + (py - edge["ymin"]) * edge["inv_slope"]
            if x_cross > px:
                crossings.append((x_cross, edge["direction"]))
    winding = sum(direction for (x, direction) in crossings)
    return crossings, winding


# ---------------------------------------------------------------- span seed fill

def is_fillable(x, y, fill_colour, boundary_colour, canvas:Canvas):
    c = canvas.get_pixel(x, y)
    return c is not None and c != boundary_colour and c != fill_colour


def span_seed_fill(x, y, fill_colour, boundary_colour, canvas:Canvas):
    """Boundary fill by spans, WITHOUT recursion (notes p.10: 'more efficient methods fill
    horizontal pixel spans'). A stack holds seeds; each seed fills its whole horizontal run,
    then only ONE seed per run of fillable pixels above and below is stored.
    Returns (number of spans filled, largest number of seeds stored at once)."""
    stack = [(x, y)]
    spans = 0
    biggest_stack = 1
    while stack:
        (sx, sy) = stack.pop()
        if not is_fillable(sx, sy, fill_colour, boundary_colour, canvas):
            continue
        left = sx                                   # walk left to the boundary
        while is_fillable(left - 1, sy, fill_colour, boundary_colour, canvas):
            left = left - 1
        right = sx                                  # walk right to the boundary
        while is_fillable(right + 1, sy, fill_colour, boundary_colour, canvas):
            right = right + 1
        for px in range(left, right + 1):           # fill the whole run at once
            canvas.set_pixel(px, sy, fill_colour)
        spans = spans + 1

        for ny in (sy + 1, sy - 1):                 # the rows above and below
            px = left
            while px <= right:
                if is_fillable(px, ny, fill_colour, boundary_colour, canvas):
                    while px <= right and is_fillable(px, ny, fill_colour, boundary_colour, canvas):
                        px = px + 1
                    stack.append((px - 1, ny))      # one seed: the right end of this run
                else:
                    px = px + 1
        biggest_stack = max(biggest_stack, len(stack))
    return spans, biggest_stack
