from toolkit.canvas import Canvas, RED

def draw_line_simple(x1, y1, x2, y2, canvas:Canvas):
    m =  (y2 - y1) / (x2 - x1)
    
    canvas.set_pixel(x1, y1, RED)
    
    for x in range(x1, x2):
        y = round(y1 + m * (x - x1))
        
        canvas.set_pixel(x, y, RED)
        
    canvas.set_pixel(x2, y2, RED)

def draw_bresenham_line(x1, y1, x2, y2, canvas:Canvas, colour=RED, show_steps=False):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    sx = 1 if x2 >= x1 else -1
    sy = 1 if y2 >= y1 else -1

    x = x1
    y = y1

    if dx >= dy:
        p = 2*dy - dx
        for i in range(dx + 1):            
            canvas.set_pixel(x, y, colour)
            if show_steps:
                print(f"{x:3} {y:3} {p:4}")
            if p < 0:
                p = p + (2*dy)
            else:
                y = y + sy
                p = p + ((2*dy) - (2*dx))
            x = x + sx
    else:
        p = 2*dx - dy
        for i in range(dy + 1):            
            canvas.set_pixel(x, y, colour)
            if show_steps:
                print(f"{x:3} {y:3} {p:4}")
            if p < 0:
                p = p + (2*dx)
            else:
                x = x + sx
                p = p + ((2*dx) - (2*dy))
            y = y + sy