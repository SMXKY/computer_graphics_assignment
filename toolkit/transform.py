"""3 x 3 homogeneous transformation matrices, written like the notes (Unit 2):

      [x']   [a b c] [x]
      [y'] = [d e f] [y]          P' = M . P   (the point is a COLUMN)
      [1 ]   [0 0 1] [1]

Composite M = A . B . C is applied RIGHT TO LEFT: first C, then B, then A (notes p.15-17).
Angles are in degrees; positive = anticlockwise.
"""

import math


def identity():
    return [[1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]]


def translate(tx, ty):
    return [[1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]]


def rotate(degrees):
    a = math.radians(degrees)
    c = math.cos(a)
    s = math.sin(a)
    return [[c, -s, 0],
            [s,  c, 0],
            [0,  0, 1]]


def scale(sx, sy):
    return [[sx, 0, 0],
            [0, sy, 0],
            [0,  0, 1]]


def shear_x(shx):
    # x' = x + shx * y ,  y' = y
    return [[1, shx, 0],
            [0,   1, 0],
            [0,   0, 1]]


def shear_y(shy):
    # x' = x ,  y' = y + shy * x
    return [[1,   0, 0],
            [shy, 1, 0],
            [0,   0, 1]]


def reflect_x():
    # Reflection about the x axis: x' = x, y' = -y
    return [[1,  0, 0],
            [0, -1, 0],
            [0,  0, 1]]


def multiply(A, B):
    """Matrix product A . B (row of A times column of B)."""
    result = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    for i in range(3):
        for j in range(3):
            for k in range(3):
                result[i][j] = result[i][j] + A[i][k] * B[k][j]
    return result


def compose(*matrices):
    """compose(A, B, C) = A . B . C  -> applied to a point: first C, then B, then A."""
    result = identity()
    for M in matrices:
        result = multiply(result, M)
    return result


def apply(M, point):
    """P' = M . P for one point (x, y)."""
    (x, y) = point
    new_x = M[0][0] * x + M[0][1] * y + M[0][2]
    new_y = M[1][0] * x + M[1][1] * y + M[1][2]
    return (new_x, new_y)


def apply_all(M, points):
    return [apply(M, p) for p in points]


# ---------------------------------------------------------------- inverse of a composite

def step_matrix(step):
    """A step is written like ("translate", tx, ty), ("rotate", deg), ("scale", sx, sy),
    ("shear_x", shx) or ("shear_y", shy)."""
    kind = step[0]
    if kind == "translate":
        return translate(step[1], step[2])
    if kind == "rotate":
        return rotate(step[1])
    if kind == "scale":
        return scale(step[1], step[2])
    if kind == "shear_x":
        return shear_x(step[1])
    if kind == "shear_y":
        return shear_y(step[1])
    raise ValueError(f"unknown step {kind}")


def inverse_step(step):
    """The inverse of each basic transformation is easy:
       T(tx,ty) -> T(-tx,-ty),  R(a) -> R(-a),  S(sx,sy) -> S(1/sx,1/sy),  Sh(k) -> Sh(-k)"""
    kind = step[0]
    if kind == "translate":
        return ("translate", -step[1], -step[2])
    if kind == "rotate":
        return ("rotate", -step[1])
    if kind == "scale":
        return ("scale", 1 / step[1], 1 / step[2])
    if kind in ("shear_x", "shear_y"):
        return (kind, -step[1])
    raise ValueError(f"unknown step {kind}")


def composite(steps):
    """M = M1 . M2 . ... . Mn  for steps written in that order."""
    return compose(*[step_matrix(s) for s in steps])


def inverse_composite(steps):
    """(M1 . M2 . ... . Mn)^-1 = Mn^-1 . ... . M2^-1 . M1^-1
    -> REVERSE the order and invert every step."""
    return compose(*[step_matrix(inverse_step(s)) for s in reversed(steps)])


# ---------------------------------------------------------------- reflection about y = mx + c

def reflect_about_line(m, c):
    """M = T(0, c) . R(theta) . Ref_x . R(-theta) . T(0, -c)  with tan(theta) = m.
    Read right to left: move the line down onto the origin, turn it onto the x axis,
    reflect about the x axis, turn back, move back up."""
    theta = math.degrees(math.atan(m))
    return compose(translate(0, c), rotate(theta), reflect_x(), rotate(-theta), translate(0, -c))


def rounded(M, places=6):
    """Matrix with tiny floating-point errors removed, for printing (e.g. 6.1e-17 -> 0)."""
    return [[round(v, places) + 0.0 for v in row] for row in M]
