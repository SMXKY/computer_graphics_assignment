from toolkit.canvas import Canvas, WHITE, RED

def draw_bresenham_line_simple(x1, y1, x2, y2, canvas:Canvas):
    m =  (y2 - y1) / (x2 - x1)
    
    canvas.set_pixel(x1, y1, RED)
    
    for x in range(x1, x2):
        y = round(y1 + m * (x - x1))
        
        canvas.set_pixel(x, y, RED)
        
    canvas.set_pixel(x2, y2, RED)

def draw_bresenham_line(x1, y1, x2, y2, canvas:Canvas):
    dx = x2 - x1
    dy = y2 - y1
    
    p = 2*dy - dx
    
    y=y1
    
    for x in range(x1, x2):
        canvas.set_pixel(x, y, RED)
        
        if p < 0:
            p = p + (2*dy)
        else:
            y = y + 1
            p = p + ((2*dy) - (2*dx))
        
        
    canvas.set_pixel(x2, y2, RED)
    
img = Canvas(400, 400, WHITE)
draw_bresenham_line(0, 0, 399, 399, img)
img.save("output/line.png")
    
    
img = Canvas(20, 20, WHITE)
draw_bresenham_line(5, 5, 17, 12, img)
img.save("output/line_assignment_test.png")
    