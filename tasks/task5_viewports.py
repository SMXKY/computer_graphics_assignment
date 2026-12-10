"""Task 5.2: two viewports side by side; the ARROW KEYS move the zoom window.
Run:  python -m tasks.task5_viewports

Tkinter is only used to SHOW the finished picture and read the keys; every pixel is drawn
by our own code (draw_two_viewports in tasks/task5.py).
"""

import tkinter as tk

from PIL import ImageTk

from tasks.task5 import draw_two_viewports, TEST_WINDOW

STEP = 1          # world units moved per key press


class ViewportApp:
    def __init__(self, root):
        self.root = root
        self.window = list(TEST_WINDOW)          # [xmin, ymin, xmax, ymax]
        self.label = tk.Label(root)
        self.label.pack()
        tk.Label(root, text="Arrow keys move the zoom window").pack()
        root.bind("<Left>", lambda e: self.move(-STEP, 0))
        root.bind("<Right>", lambda e: self.move(STEP, 0))
        root.bind("<Up>", lambda e: self.move(0, STEP))
        root.bind("<Down>", lambda e: self.move(0, -STEP))
        self.redraw()

    def move(self, dx, dy):
        self.window[0] += dx
        self.window[2] += dx
        self.window[1] += dy
        self.window[3] += dy
        print("zoom window:", tuple(self.window))
        self.redraw()

    def redraw(self):
        canvas = draw_two_viewports(tuple(self.window))
        self.photo = ImageTk.PhotoImage(canvas.img)    # keep a reference, or Tk drops the image
        self.label.config(image=self.photo)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Task 5: overview and zoom viewports")
    ViewportApp(root)
    root.mainloop()
