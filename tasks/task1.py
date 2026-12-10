from toolkit.canvas import Canvas, WHITE, RED
from toolkit.lines import draw_bresenham_line
    
img = Canvas(400, 400, WHITE)
draw_bresenham_line(0, 0, 399, 399, img)
img.save("output/line.png")
    
    
img = Canvas(20, 20, WHITE)
print("Assignment test case: Bresenham (5,5) -> (17,12)")
draw_bresenham_line(5, 5, 17, 12, img, show_steps=True)   # prints the decision parameters
img.save("output/line_assignment_test.png")


img = Canvas(20, 20, WHITE)
draw_bresenham_line(17, 12, 5, 5, img)    # same line, drawn BACKWARDS
img.save("output/line_backwards.png")

img = Canvas(20, 20, WHITE)
draw_bresenham_line(5, 5, 8, 17, img)     # a STEEP line
img.save("output/line_step.png")
    