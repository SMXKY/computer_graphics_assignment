# COME5101 – 2D Graphics Toolkit (Group N)

A small 2D graphics toolkit written from first principles: **every pixel is set by our own code**.
Libraries are used only to create a blank image, set one pixel, and save/show the image
(Pillow `Image.new` / `putpixel` / `getpixel` / `save`, Tkinter window). No `ImageDraw`, no library
lines, shapes, text, fills, transforms or clipping.

Coordinates: pixel (x, y) at integer positions, **y increases upwards** (the y-flip is done in one
place, `Canvas.set_pixel`).

## Setup

```
python -m venv .venv
.venv\Scripts\activate            (Windows)   |   source .venv/bin/activate   (Linux/Mac)
python -m pip install -r requirements.txt
```
Only dependency: **Pillow**. Tkinter comes with Python.

## How to run (always from this folder)

| Program | Command | What it does |
|---|---|---|
| Task 1 – styled lines | `python -m tasks.task1` | Bresenham test case with decision parameters, 8 octants, dashed/dotted/thick lines, graph paper |
| Task 2 – ellipses | `python -m tasks.task2` | Midpoint ellipse test case (both regions), circle check, atom picture |
| Task 3 – filling | `python -m tasks.task3` | Star with even-odd and non-zero rules, pattern fills, span seed fill |
| Task 4 – transformations | `python -m tasks.task4` | Reflection test case, notes' examples, inverse composite, solar-system animation (36 frames + GIF) |
| Task 5 – clipping | `python -m tasks.task5` | Region codes, clipped segments, every intermediate polygon, two-viewport picture |
| Task 5 – interactive viewports | `python -m tasks.task5_viewports` | Overview + zoom viewport; **arrow keys move the zoom window** |
| Task 6 – chart plotter | `python -m tasks.task6_plotter [data.csv]` | Bar chart + dashed line graph from `data/rainfall_bamenda.csv` (or any `month,rainfall_mm` file) |
| All tests | `python -m unittest -v` | 62 tests, including every expected result on the assignment sheet |

All images are written to `output/` (animation frames in `output/solar/`).

> Why `python -m tasks.task1` and not `python tasks/task1.py`? With `-m`, Python searches for
> imports from the current folder, so `from toolkit... import ...` works.

## Project layout

```
toolkit/              the reusable library (algorithms only)
  canvas.py           Canvas: set_pixel / get_pixel with y-up, save
  lines.py            Bresenham (8 octants), dash/dot bit patterns, thick lines        Task 1
  ellipse.py          midpoint ellipse (2 regions), circle, filled circle              Task 2
  fill.py             scan-line fill (ET/AET, even-odd & non-zero), patterns, span seed fill   Task 3
  transform.py        3x3 homogeneous matrices, composites & inverses, reflection      Task 4
  clip.py             Cohen-Sutherland, Sutherland-Hodgman, point clipping, window-to-viewport  Task 5
  text.py             5x7 bitmap font (text drawn pixel by pixel)                      Task 6
tasks/                one runnable program per task (pictures + printed test values)
tests/                unit tests against the sheet's expected results
data/                 input data for the plotter
output/               generated images and animation frames
```

## Data

`data/rainfall_bamenda.csv` holds approximate monthly rainfall for Bamenda in mm, used as sample
data for the plotter. Replace it with official figures if needed; the format is `month,rainfall_mm`.
