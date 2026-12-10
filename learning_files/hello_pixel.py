from PIL import Image

WIDTH=5
HEIGHT=3
STARTING_COLOR=(255, 255, 255)
NEW_COLOR=(255, 0, 0)

img = Image.new("RGB", (WIDTH, HEIGHT), color=STARTING_COLOR)
img.putpixel((0, 0), NEW_COLOR)
img.save("hello.png")
