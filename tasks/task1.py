from toolkit.canvas import Canvas, WHITE, RED

def draw_bresenham_line(x1, y1, x2, y2, canvas:Canvas):
    m =  (y2 - y1) / (x2 - x1)
    
    canvas.set_pixel(x1, y1, RED)
    
    for x in range(x1, x2):
        y = round(y1 + m * (x - x1))
        
        canvas.set_pixel(x, y, RED)
        
    canvas.set_pixel(x2, y2, RED)
    
img = Canvas(400, 400, WHITE)
draw_bresenham_line(0, 0, 399, 399, img)
img.save("output/line.png")

small = Canvas(8, 5, WHITE)
draw_bresenham_line(1, 1, 6, 3, small)
small.save("output/line_check.png")