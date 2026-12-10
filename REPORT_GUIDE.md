# Report Guide – COME5101 Group Assignment (2D Graphics Toolkit)

**Who this is for:** whoever writes the report (max **15 pages**, submitted as a PDF in the ZIP), and
every member preparing for the **demo**, where any member may be asked to explain any part.

**How to use it:** each task section below lists what earns each mark, the pseudocode (ready to
paste), the explanation points, the **real test output** (copied from our programs), the screenshots
to include, and likely examiner questions with answers.

> **Golden rule for the report:** the lecturer's notes are the reference. For every algorithm we say
> where it comes from (notes page, or the assignment sheet when the notes don't cover it) and show
> that our output matches the sheet's expected results.

---

## 0. Marking scheme → where each mark comes from

| Task | Algorithm & code | Tests & output | Explanation | What earns it |
|---|---|---|---|---|
| 1 Styled lines | 3 | 1 | 1 | Bresenham 8 octants (integer only), bit-pattern styles, thick lines, graph paper; **test case matches exactly + decision parameters printed** |
| 2 Ellipses | 2 | 1 | 1 | Two regions, 4-way symmetry; circle when rx = ry; atom with rotated points + filled nucleus; **p1 = −332 and the listed points** |
| 3 Filling | 3 | 2 | 1 | ET + AET, even-odd AND non-zero, 3 patterns, span seed fill without recursion; **star test: pentagon empty vs filled, winding number 2** |
| 4 Transformations | 3 | 1 | 1 | Matrix module, inverse of composite (reverse order), reflect_about_line, ≥36-frame hierarchy animation; **(4,1)→(0,5)→(4,1), the matrix** |
| 5 Clipping | 3 | 2 | 1 | Cohen–Sutherland, Sutherland–Hodgman, point clipping, window-to-viewport, 2 viewports + arrow keys; **codes, clipped segment, rejection, hexagon; codes and intermediate polygons printed** |
| 6 Plotter / report / demo | 2 | 1 | 1 | Program 2 · Report 1 · Demo 1 |
| **Total** | | | | **30** |

"Tests and output" marks need **both**: the printed output (screenshot of the terminal) **and** the
picture. Paste both for every test case.

---

## 1. Suggested report structure (15 pages)

| Section | Pages | Content |
|---|---|---|
| Cover + contents | 1 | Title, course, group number, members |
| 1. Introduction & toolkit design | 1 | Aim; the "draw pixels ourselves" rule; Python + Pillow (only blank image / set pixel / save) + Tkinter (only display/keys); y-up convention; layout toolkit/ tasks/ tests/ |
| 2. Task 1 – Styled lines | 2 | Section 3 of this guide |
| 3. Task 2 – Ellipses | 1.5 | Section 4 |
| 4. Task 3 – Filling | 2.5 | Section 5 |
| 5. Task 4 – Transformations | 2 | Section 6 |
| 6. Task 5 – Clipping & viewports | 2.5 | Section 7 |
| 7. Task 6 – Chart plotter | 1.5 | Section 8 |
| 8. Testing summary + conclusion | 0.5 | "62 automated tests, all pass" (`python -m unittest -v` screenshot) |
| Contribution table (signed) | 0.5 | Section 10 |

For each task use the same five headings: **Algorithm (source) · Pseudocode · Explanation ·
Test results · Output images.**

---

## 2. Introduction: points to write

- **Library rule:** Pillow is used only for `Image.new` (blank image), `putpixel`/`getpixel` (one pixel)
  and `save`. Tkinter only shows the finished image and reads arrow keys. We never import
  `ImageDraw`. Even text is drawn pixel by pixel from our own 5×7 bitmap font (notes p.5: bitmaps for characters).
- **y-up convention:** Pillow's row 0 is the top; the course uses y = 0 at the bottom. `set_pixel`
  converts once: **row = (height − 1) − y**. Every algorithm uses y-up and never thinks about it again.
- **Off-image pixels are ignored** by `set_pixel` (valid x = 0…width−1, y = 0…height−1). Without this,
  Pillow reads negative indexes from the end and draws on the wrong side. This is a memory-safety
  check, **not clipping** (clipping is Task 5, done on the geometry).
- **Structure:** `toolkit/` (algorithms, reused by every task and by the plotter), `tasks/` (one
  program per task), `tests/` (automated checks against the sheet).

---

## 3. Task 1 – Styled lines (5 marks)

**Source:** Bresenham, notes p.4–5 (`p0 = 2Δy − Δx`; if p < 0: p += 2Δy, else y++, p += 2(Δy − Δx)).
**Code:** `toolkit/canvas.py`, `toolkit/lines.py`, `tasks/task1.py`.

### Pseudocode
```
BRESENHAM(x1, y1, x2, y2):
    dx ← |x2 − x1| ;  dy ← |y2 − y1|
    sx ← +1 if x2 ≥ x1 else −1 ;  sy ← +1 if y2 ≥ y1 else −1
    x ← x1 ;  y ← y1
    if dx ≥ dy:                               // gentle: |slope| ≤ 1, x is the major axis
        p ← 2dy − dx
        repeat dx + 1 times:
            PLOT(x, y)
            if p < 0:  p ← p + 2dy
            else:      y ← y + sy ;  p ← p + 2dy − 2dx
            x ← x + sx
    else:                                     // steep: same with x and y swapped
        p ← 2dx − dy
        repeat dy + 1 times:
            PLOT(x, y)
            if p < 0:  p ← p + 2dx
            else:      x ← x + sx ;  p ← p + 2dx − 2dy
            y ← y + sy

PLOT(x, y) for pixel number i along the line (styles):
    if pattern ≠ none and pattern[i mod len(pattern)] = '0':  skip      // dashes/dots
    draw `width` pixels centred on (x, y), PERPENDICULAR to the major axis:
        gentle line → vertical span (x, y−w/2 … y+w/2)
        steep line  → horizontal span (x−w/2 … x+w/2, y)
```

### Explanation points
- **Why Bresenham:** the simple method `y = y1 + m(x − x1)` needs decimals and a `round()` per pixel.
  Bresenham keeps an integer decision parameter p = Δx·(d_lower − d_upper), so only integer additions are used.
- **Derivation** (notes p.4–5): d1 − d2 = 2m(x_k+1) − 2y_k + 2b − 1. Multiply by Δx → p_k = 2Δy·x_k − 2Δx·y_k + c.
  Then p_{k+1} − p_k = 2Δy − 2Δx(y_{k+1} − y_k), so p0 = 2Δy − Δx.
- **8 octants** = 4 directions (handled by `abs()` and the step signs sx, sy) × 2 slope cases
  (handled by swapping the roles of x and y when |Δy| > |Δx|).
- **`p < 0` and not `p ≤ 0`:** in the test case p = 0 at x = 10, and the sheet's pixel (11, 9) needs "go up" on a tie.
- **Line styles:** a bit pattern such as `11110000` repeats along the line; pixel number i is drawn
  only if bit (i mod 8) is 1. Dashed = `11110000`, dotted = `10`.
- **Thick lines:** w pixels perpendicular to the major axis (the sheet's method). Gentle lines get a
  vertical span; steep lines a horizontal span.
- **Graph paper:** 20 × 20 cells of 20 px: dotted grey grid lines + solid 3-pixel black axes through the centre.

### Test results (paste)
```
Assignment test case: Bresenham (5,5) -> (17,12)
dx = 12, dy = 7, p0 = 2*dy - dx = 2
  x   y    p
  5   5    2
  6   6   -8
  7   6    6
  8   7   -4
  9   7   10
 10   8    0
 11   9  -10
 12   9    4
 13  10   -6
 14  10    8
 15  11   -2
 16  11   12
 17  12    2
```
(p printed beside each pixel is the value used to choose the NEXT pixel.)
Pixels: (5,5) (6,6) (7,6) (8,7) (9,7) (10,8) (11,9) (12,9) (13,10) (14,10) (15,11) (16,11) (17,12): **matches the sheet exactly.**

Automated tests (`tests/test_lines.py`): exact test pixels; all 8 octants (start, end, length, no
gaps); backwards = forwards; point/horizontal/vertical/45°; dashed and dotted patterns; thick gentle
and steep lines; width 1 = plain line.

### Screenshots
`output/line_assignment_test.png` (+ terminal output), `task1_octants.png`, `task1_styles.png`, `task1_graph_paper.png`.

### Demo questions
- *Why is y = height − 1 − y?* Rows start at 0 at the top; the last row is height − 1.
- *Drawing the test line backwards gives (11,8), not (11,9). Why?* That is the step where p = 0, a tie
  (the line is exactly halfway). Both pixels are equally close; the direction decides.
- *How does one function do 8 octants?* abs + sx/sy for direction, the steep branch for slope > 1.

---

## 4. Task 2 – Ellipses (4 marks)

**Source:** the midpoint ellipse formulas on the assignment sheet (p1 = ry² − rx²ry + ¼rx²); this is the
same midpoint idea as the notes' **midpoint circle** (p.6–9), extended to two radii.
**Code:** `toolkit/ellipse.py`, `tasks/task2.py`.

### Pseudocode
```
MIDPOINT_ELLIPSE(xc, yc, rx, ry):
    x ← 0 ;  y ← ry ;  plot4(x, y)
    // Region 1: slope between 0 and −1, x moves every step
    p1 ← ry² − rx²·ry + ¼rx²
    while 2ry²x < 2rx²y:
        x ← x + 1
        if p1 < 0:  p1 ← p1 + 2ry²x + ry²
        else:       y ← y − 1 ;  p1 ← p1 + 2ry²x − 2rx²y + ry²
        plot4(x, y)
    // Region 2: slope steeper than −1, y moves every step
    p2 ← ry²(x + ½)² + rx²(y − 1)² − rx²ry²
    while y > 0:
        y ← y − 1
        if p2 > 0:  p2 ← p2 − 2rx²y + rx²
        else:       x ← x + 1 ;  p2 ← p2 + 2ry²x − 2rx²y + rx²
        plot4(x, y)

plot4(x, y):  plot (xc±x, yc±y)          // four-way symmetry
```

### Explanation points
- **Decision parameter:** the ellipse function f(x, y) = ry²x² + rx²y² − rx²ry² is evaluated at the
  **midpoint** between the two candidate pixels: < 0 means the midpoint is inside, so keep the outer pixel.
- **Two regions:** where the curve is flatter than 45° (2ry²x < 2rx²y), x steps every time; after that, y steps every time.
- **Four-way symmetry:** an ellipse is symmetric about both axes, so we compute only the first quadrant.
  (A circle has 8-way symmetry; an ellipse only 4.)
- **Circle as a special case:** with rx = ry = r, region 1 is the notes' circle algorithm multiplied
  by r² (p1 = r²(5/4 − r)). We **proved it**: for every radius 1–60 the pixels are identical to the
  notes' midpoint circle (`midpoint_circle_points`, written exactly as in the notes).
- **Atom:** points of one ellipse centred on (0, 0) are rotated by 0°, 60°, 120° with the Task 4
  matrix `T(200,200)·R(θ)` and rounded. The nucleus is a circle filled with our span seed fill.
  Small gaps can appear on rotated ellipses because the rotated points are rounded; the sheet asks
  for rotating the plotted points, so that is expected.

### Test results (paste)
```
Region 1: p1 = ry^2 - rx^2*ry + rx^2/4 = -332
  p      next point
  -332   (1,6)
  -224   (2,6)
   -44   (3,6)
   208   (4,5)
  -108   (5,5)
   288   (6,4)
   244   (7,3)
Region 2: p2 = ry^2(x+1/2)^2 + rx^2(y-1)^2 - rx^2*ry^2 = -23
   -23   (8,2)
   361   (8,1)
   297   (8,0)
Circle check: ellipse(r, r) vs the notes' midpoint circle: r = 5, 10, 50, 100: identical pixels
```
**Matches the sheet:** p1 = −332; region 1 (1,6)…(7,3); region 2 (8,2) (8,1) (8,0).

### Screenshots
`task2_test_case.png`, `task2_ellipses.png`, `task2_circle_check.png` (red = our ellipse, blue = notes' circle), `task2_atom.png`.

### Demo question
- *Why are the electrons orange?* Each electron's centre lies on its orbit line. With the same colour,
  the boundary seed fill would find its first pixel "already filled" and stop.

---

## 5. Task 3 – Polygon filling (6 marks)

**Source:** scan-line fill, inside-outside tests (odd-even, non-zero winding) and boundary fill:
notes p.9–11. The span version follows notes p.10: "more efficient methods fill horizontal pixel spans".
**Code:** `toolkit/fill.py`, `tasks/task3.py`.

### Pseudocode
```
SCANLINE_FILL(polygon, rule, pattern):
    ET ← for each non-horizontal edge: {ymin, ymax, x at ymin, 1/m, direction = +1 up / −1 down},
         stored under its first scan line ⌈ymin⌉
    AET ← empty
    for y from the lowest scan line up:
        add ET[y] to AET
        remove edges with ymax ≤ y                    // edge covers ymin ≤ y < ymax
        sort AET by x
        if rule = even-odd:  spans ← (x1,x2), (x3,x4), …
        if rule = non-zero:  w ← 0; walk the crossings left to right, w ← w + direction;
                             a span starts when w leaves 0 and ends when w returns to 0
        for each span, for x from ⌈xleft⌉ to ⌊xright⌋:  colour ← PATTERN(x, y); plot if not none
        for each edge in AET:  x ← x + 1/m           // incremental: no new intersection maths

PATTERN(x, y):  solid → colour
                checkerboard → colour if (⌊x/4⌋ + ⌊y/4⌋) is even
                hatch → colour if (x − y) mod 8 < 2

SPAN_SEED_FILL(seed, fill, boundary):                 // no recursion
    stack ← [seed]
    while stack not empty:
        (x, y) ← pop
        if pixel is boundary or fill: continue
        walk left and right to the boundary → [xl, xr];  fill the whole run
        for the rows y+1 and y−1:  for each run of fillable pixels within [xl, xr]:
            push ONE seed (the right end of the run)
```

### Explanation points
- **Edge table / active edge table:** the ET holds every edge by its starting scan line. The AET holds
  only the edges crossing the current scan line, with their current x. x is updated by adding 1/m,
  so this is incremental, like Bresenham.
- **The notes' vertex rule** (a vertex counts twice only if both edges are on the same side of the
  scan line) is implemented by letting each edge cover **ymin ≤ y < ymax**:
  - a vertex in the middle of a chain → one edge ends there, the next starts → counted **once** ✔
  - a local minimum → both edges start there → counted **twice** ✔
  - a local maximum → both edges end there → counted **zero** times (still even) ✔
- **Even-odd vs non-zero:** even-odd fills between crossing pairs (odd = inside). Non-zero adds +1 for
  an upward edge and −1 for a downward one; inside if the total is not 0. They differ only where the
  polygon crosses itself, as in the star's centre.
- **Patterns** are chosen from the pixel position only, so neighbouring shapes line up. `//` in Python
  is floor division, exactly ⌊x/4⌋ (also for negative x).
- **Span seed fill vs the notes' recursive boundary fill:** recursion makes one call per pixel and can
  overflow the stack. The span version fills a whole run at once and stores only one seed per run
  above and below. In our demo it filled 570 runs with **at most 3 seeds stored**.

### Test results (paste)
```
Ray from the centre (10, 9) to the right crosses 2 edges:
  at x = 13.00, edge going UP (+1)
  at x = 16.27, edge going UP (+1)
  even-odd: 2 crossings -> even -> OUTSIDE (empty)
  non-zero: winding number = 2 -> INSIDE (filled)
scan line y=180 (centre, scaled x20): crossings x=74.55 (down), x=140.00 (down), x=260.00 (up), x=325.45 (up)
Span seed fill from (60, 60): 570 spans filled, at most 3 seeds stored at once
```
**Matches the sheet:** even-odd → pentagon empty; non-zero → filled; 2 crossings in the same direction, winding number 2.
On the y = 180 scan line: even-odd fills 74.55–140 and 260–325.45; non-zero's running total is −1, −2, −1, 0 → fills 74.55–325.45.

### Screenshots
`task3_star_even_odd.png`, `task3_star_non_zero.png`, `task3_patterns.png`, `task3_seed_fill.png` (concave U with an island).

---

## 6. Task 4 – Transformations and hierarchy (5 marks)

**Source:** notes Unit 2 p.12–22: homogeneous 3×3 matrices, column points P′ = M·P, composite
matrices, non-commutativity, reflection about the x axis.
**Code:** `toolkit/transform.py`, `tasks/task4.py`.

### Pseudocode
```
T(tx,ty) = [[1,0,tx],[0,1,ty],[0,0,1]]       R(θ) = [[cosθ,−sinθ,0],[sinθ,cosθ,0],[0,0,1]]
S(sx,sy) = [[sx,0,0],[0,sy,0],[0,0,1]]       Shx(k) = [[1,k,0],[0,1,0],[0,0,1]]   Ref_x = [[1,0,0],[0,−1,0],[0,0,1]]

MULTIPLY(A, B):  C[i][j] = Σk A[i][k]·B[k][j]
APPLY(M, (x, y)):  (M00x + M01y + M02,  M10x + M11y + M12)
COMPOSE(M1, …, Mn) = M1·M2·…·Mn                 // applied to a point: Mn first, M1 last
INVERSE_COMPOSITE(steps) = inverse(Mn)·…·inverse(M1)
    inverse T(tx,ty)=T(−tx,−ty), R(θ)=R(−θ), S(sx,sy)=S(1/sx,1/sy), Sh(k)=Sh(−k)

REFLECT_ABOUT_LINE(m, c):
    θ ← atan(m)
    return T(0,c) · R(θ) · Ref_x · R(−θ) · T(0,−c)

SOLAR SYSTEM, frame f (f = 0…35):
    Sun    = T(200,200)
    Planet = Sun · R(10f) · T(130,0)              // child = parent · own motion
    Moon   = Planet · R(40f) · T(32,0)
    centre of each body = APPLY(matrix, (0,0));  draw = midpoint circle + span seed fill
```

### Explanation points
- **Homogeneous coordinates** (notes p.12): the third coordinate 1 lets translation be a matrix
  product too, so any sequence becomes one matrix.
- **Order** (notes p.15–17): M = A·B applies B first. A·B ≠ B·A (rotate-then-translate ≠ translate-then-rotate).
- **Inverse of a composite:** (M1·M2·…·Mn)⁻¹ = Mn⁻¹·…·M1⁻¹. Each basic inverse is trivial, so no general
  matrix inversion is needed. Checked: M·M⁻¹ = identity.
- **Reflection about y = mx + c**, read right to left: move the line down to the origin, rotate it onto
  the x axis, reflect, rotate back, move back up.
- **Hierarchy:** the moon's matrix contains the planet's matrix, so the moon automatically follows
  the planet: one rotation angle per body, no extra maths.

### Test results (paste)
```
Composite T(0,c) . R(theta) . Ref_x . R(-theta) . T(0,-c) =
    [0.0, 1.0, -1.0]
    [1.0, 0.0, 1.0]
    [0.0, 0.0, 1.0]
(4, 1) -> (0.00, 5.00)
(0.00, 5.00) -> (4.00, 1.00)
Notes example, rotate 30°: (-1.34, 22.32), (3.66, 13.66), (12.32, 18.66)
Notes example, T(5,10)·R(30): (3.66, 32.32), (8.66, 23.66), (17.32, 28.66)
M . M^-1 = identity
```
**Matches the sheet AND the worked examples in the notes** (p.13, p.16–17).

### Screenshots
`task4_reflection.png` (blue triangle, dashed line y = x + 1, red mirror image), 3–4 frames from `output/solar/`,
mention `task4_solar_system.gif` (36 frames).

---

## 7. Task 5 – Clipping and viewports (6 marks)

**Source:** notes Unit 2 Part II p.23–29: windows vs viewports, Cohen–Sutherland (codes, OR test, AND
test, edge order Left-Right-Bottom-Top), Sutherland–Hodgman (four edge types, intersection formulas).
**Code:** `toolkit/clip.py`, `tasks/task5.py`, `tasks/task5_viewports.py`.

### Pseudocode
```
CODE(x, y):  bit LEFT(0001) if x < xmin; RIGHT(0010) if x > xmax;
             BOTTOM(0100) if y < ymin; TOP(1000) if y > ymax

COHEN_SUTHERLAND(P1, P2):
    loop:
        c1 ← CODE(P1) ;  c2 ← CODE(P2)
        if c1 OR c2 = 0000:  accept (P1, P2)
        if c1 AND c2 ≠ 0000:  reject
        P ← the endpoint whose code ≠ 0000 ;  m ← (y2 − y1)/(x2 − x1)
        first set bit in the order L, R, B, T:
            L: x = xmin, y = y1 + m(xmin − x1)        R: x = xmax, y = y1 + m(xmax − x1)
            B: y = ymin, x = x1 + (ymin − y1)/m       T: y = ymax, x = x1 + (ymax − y1)/m
        replace P with the intersection

SUTHERLAND_HODGMAN(polygon):
    for edge in [left, top, right, bottom]:
        output ← []
        for each polygon edge S → P:
            S in,  P in  : add P                      (1: inside)
            S in,  P out : add I                      (2: leaving)
            S out, P out : add nothing                (3: outside)
            S out, P in  : add I, then P              (4: entering)
        polygon ← output ;  print polygon

POINT_CLIP(x, y):  keep if xmin ≤ x ≤ xmax and ymin ≤ y ≤ ymax

WINDOW_TO_VIEWPORT(xw, yw):
    sx ← (xvmax − xvmin)/(xwmax − xwmin) ;  sy ← (yvmax − yvmin)/(ywmax − ywmin)
    xv ← xvmin + (xw − xwmin)·sx ;  yv ← yvmin + (yw − ywmin)·sy
    (= the composite matrix T(xvmin,yvmin)·S(sx,sy)·T(−xwmin,−ywmin))
```

### Explanation points
- **Bit order:** we use TOP-BOTTOM-RIGHT-LEFT (1000/0100/0010/0001) because the sheet's test codes
  use it: (5,15) is left of the window → 0001; (35,30) is right and above → 1010. Clipping reads the
  bits in the order Left, Right, Bottom, Top, as in the notes (p.26).
- **Trivial tests:** OR = 0000 → both inside; AND ≠ 0000 → both on the same outside side → reject
  without computing anything. Test 2: AND = 0001 (both left of the window).
- **Sutherland–Hodgman:** clips the whole polygon against one window edge at a time, in the notes'
  figure order: left, top, right, bottom. Our final hexagon even comes out in **the same vertex order as the sheet**.
- **Two viewports:** the overview's window = the whole world (0–40); the zoom viewport's window
  = 10–30 × 10–25 (the test window), and the arrow keys move it by 1 unit. Every object is clipped
  to the window in **world** coordinates, then mapped with window-to-viewport, then drawn with our
  Bresenham / scan-line fill. The overview also shows the zoom window as a dashed rectangle.
- The zoom viewport is 379 × 285 (4:3) because the window is 20 × 15 (4:3), so nothing is stretched.

### Test results (paste)
```
Region code bits: TOP BOTTOM RIGHT LEFT
Test 1: segment (5, 15)-(35, 30)
  (5, 15) code 0001   (35, 30) code 1010
  AND = 0000, not inside -> clip against the left edge at (10, 17.5)
  (10, 17.5) code 0000   (35, 30) code 1010
  AND = 0000, not inside -> clip against the right edge at (30, 27.5)
  (10, 17.5) code 0000   (30, 27.5) code 1000
  AND = 0000, not inside -> clip against the top edge at (25, 25)
  (10, 17.5) code 0000   (25, 25) code 0000
  OR = 0000 -> accept
  result: (10, 17.5, 25.0, 25)
Test 2: segment (0, 0)-(8, 30)
  (0, 0) code 0101   (8, 30) code 1001
  AND = 0001 -> trivially reject
Test 3: triangle (15, 5), (35, 20), (20, 30)
  after left  : (15.00, 5.00) (35.00, 20.00) (20.00, 30.00)
  after top   : (19.00, 25.00) (15.00, 5.00) (35.00, 20.00) (27.50, 25.00)
  after right : (19.00, 25.00) (15.00, 5.00) (30.00, 16.25) (30.00, 23.33) (27.50, 25.00)
  after bottom: (19.00, 25.00) (16.00, 10.00) (21.67, 10.00) (30.00, 16.25) (30.00, 23.33) (27.50, 25.00)
Point clipping: (12, 12) -> kept   (35, 35) -> removed
Window-to-viewport: (10,10) -> (410, 57), (30,25) -> (789, 342); formula and matrix agree
```
**All three match the sheet.**

### Screenshots
`task5_viewports.png`, plus a screenshot of the interactive window after moving it with the arrow keys
(`python -m tasks.task5_viewports`, press arrows, take a screenshot).

---

## 8. Task 6 – Chart plotter (Program 2 marks)

**Code:** `tasks/task6_plotter.py`, data in `data/rainfall_bamenda.csv`.

### How it works (explanation)
1. **Read the data file** (CSV `month,rainfall_mm`, 12 rows).
2. **Window** (data/world) = 0–12 months × 0–350 mm (the maximum rounded up to the next 50);
   **viewport** = the plot area (70,70)–(520,400) pixels. Every point is mapped with **window-to-viewport**.
3. **Bars:** each bar is a rectangle in data units → **Sutherland–Hodgman** clip to the window → mapped →
   **scan-line fill with the hatch pattern** + outline with Bresenham.
4. **Line graph:** a segment between neighbouring months → **Cohen–Sutherland** clip → mapped →
   **dashed** (`11110000`), 2-pixel-thick Bresenham line.
5. **Markers:** **point clipping**, then a filled circle (midpoint circle + span seed fill).
6. **Axes** (2-pixel thick), **tick marks** every 50 mm and per month, dotted grid lines, **labels and
   title in our bitmap font**, and a **legend box** with a sample of each series.
7. **Saved** as `output/task6_chart.png`.
8. **Clipping proof:** `task6_chart_zoomed.png` uses the window May–Oct × 150–300 mm. The Jul/Aug/Sep bars
   are cut at 300, the line is cut at the left, top and right edges, and markers above 300 are removed.

### Pseudocode
```
PLOT(file, window):
    months, values ← READ_CSV(file)
    draw dotted grid + ticks + labels for values/months inside the window
    for each month i:
        bar ← [(i+0.2,0), (i+0.8,0), (i+0.8,v), (i+0.2,v)]
        clipped ← SUTHERLAND_HODGMAN(bar, window)
        SCANLINE_FILL(map(clipped), pattern = hatch) ; outline
    for each pair of neighbouring points (i+0.5, v):
        seg ← COHEN_SUTHERLAND(seg, window); if kept: dashed BRESENHAM(map(seg), width 2)
    for each point:  if POINT_CLIP(point): FILLED_CIRCLE(map(point))
    axes, legend, title ; SAVE
```

### Screenshots
`task6_chart.png`, `task6_chart_zoomed.png`.
Data note: the rainfall values are approximate sample figures for Bamenda; cite a source if you
replace them with official data.

---

## 9. Testing summary (for the report)

Run `python -m unittest -v` and include a screenshot: **62 tests, all OK**.

| Test file | Checks |
|---|---|
| test_canvas.py | y-up origin, corners, off-image pixels ignored |
| test_lines.py | sheet's Bresenham pixels, 8 octants, backwards, special lines, dash/dot patterns, thick lines |
| test_ellipse.py | sheet's first quadrant and p1 = −332, circle = notes' circle for r = 1…60, symmetry |
| test_fill.py | star test (both rules, winding number 2), exact rectangle, decimal vertices, patterns, seed fill (no leak, island, one span per row) |
| test_transform.py | sheet's reflection point and matrix, notes' worked examples, order matters, inverse composite, shear |
| test_clip.py | sheet's codes, clipped segment, rejection, hexagon; point clipping; viewport mapping = matrix |
| test_plotter.py | data reading, bitmap font, everything stays inside the plot area (full and zoomed) |

---

## 10. Contribution table (template: fill in and have everyone sign)

| Member | Role (from the sheet) | Code written / reviewed | Report section | Tests | Signature |
|---|---|---|---|---|---|
| | Coordinator | Task 6 integration (plotter) | Intro, Task 6, testing summary | test_plotter | |
| | Task 1 (×2) | canvas.py, lines.py | Task 1 | test_canvas, test_lines | |
| | Task 1 | | | | |
| | Task 2 | ellipse.py | Task 2 | test_ellipse | |
| | Task 3 (×2) | fill.py | Task 3 | test_fill | |
| | Task 3 | | | | |
| | Task 4 (×2) | transform.py, solar system | Task 4 | test_transform | |
| | Task 4 | | | | |
| | Task 5 (×2) | clip.py, viewports | Task 5 | test_clip | |
| | Task 5 | | | | |

The sheet also asks: **every member reviews the code of one other task**. Add a "Reviewed" column if useful.

---

## 11. Demo plan (10 minutes)

| Time | Show | Command |
|---|---|---|
| 0:00 | Rule + structure: toolkit/ tasks/ tests/, y-up in set_pixel | open `toolkit/canvas.py` |
| 1:00 | Bresenham test case printed; styles and graph paper | `python -m tasks.task1` |
| 2:30 | Ellipse test case, circle = notes' circle, atom | `python -m tasks.task2` |
| 4:00 | Star even-odd vs non-zero, patterns, seed fill | `python -m tasks.task3` |
| 5:30 | Reflection test, solar-system GIF | `python -m tasks.task4` |
| 7:00 | Clipping printout; **live arrow keys** | `python -m tasks.task5`, `python -m tasks.task5_viewports` |
| 8:30 | Chart + zoomed chart | `python -m tasks.task6_plotter` |
| 9:30 | All tests green | `python -m unittest` |

Each member should be able to explain: `set_pixel`'s y-flip, Bresenham's p, why the ellipse has two
regions, ET/AET and the two fill rules, why A·B ≠ B·A and the reflection composite, the region codes
with AND/OR, and how the plotter chains window-to-viewport → clip → draw.

---

## 12. ZIP checklist (`COME5101_GroupN.zip`)

- [ ] Re-run every program so `output/` is up to date (see README)
- [ ] `toolkit/`, `tasks/`, `tests/`, `data/`, `README.md`, `requirements.txt`
- [ ] `output/` with all images + `output/solar/` frames + GIF
- [ ] The report PDF (≤ 15 pages) with the signed contribution table
- [ ] Remove personal/scratch files (`hello_pixel.py`, `hello.png`, `.venv/`, `__pycache__/`, `LEARNING_NOTES.md`, `_claude_reference/`)
- [ ] Submit on time (−2 marks per day late)
