from PIL import Image

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 160, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 200, 0)
ORANGE = (255, 120, 0)
GREY = (150, 150, 150)
LIGHT_GREY = (210, 210, 210)
DARK_GREY = (90, 90, 90)
NAVY = (10, 15, 50)

class Canvas:
    def __init__(self, width, height, background=WHITE):
        self.width = width
        self.height = height
        self.img = Image.new("RGB", (width, height), color=background)

    def set_pixel(self, x, y, colour):
        if y > self.height-1 or y < 0:
            return
        elif x > self.width-1 or x < 0:
            return

        new_y = (self.height - 1) - y
        self.img.putpixel((x, new_y), colour)

    def get_pixel(self, x, y):
        # Same y-flip as set_pixel. Outside the image there is no colour: None
        if y > self.height-1 or y < 0:
            return None
        elif x > self.width-1 or x < 0:
            return None

        new_y = (self.height - 1) - y
        return self.img.getpixel((x, new_y))

    def save(self, filename):
        self.img.save(filename)
