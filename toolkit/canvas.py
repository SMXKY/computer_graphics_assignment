from PIL import Image

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

class Canvas:
    def __init__(self, width, height, background=WHITE):
        self.width = width
        self.height = height
        self.img = Image.new("RGB", (width, height), color=background)
    
    def set_pixel(self, x, y, colour):
        new_y = (self.height - 1) - y
        self.img.putpixel((x, new_y), colour)
        
    def save(self, filename):
        self.img.save(filename)