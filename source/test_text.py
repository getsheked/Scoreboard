from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics
from pathlib import Path
import time

options = RGBMatrixOptions()
options.rows = 32
options.cols = 64
options.hardware_mapping = "adafruit-hat"
options.gpio_slowdown = 2
options.brightness = 50
options.drop_privileges = False

matrix = RGBMatrix(options=options)
canvas = matrix.CreateFrameCanvas()

font = graphics.Font()
font_path = Path(__file__).parent / "fonts" / "5x7.bdf"

print("Font path:", font_path)
print("Font exists:", font_path.exists())

font.LoadFont(str(font_path))

white = graphics.Color(255, 255, 255)

try:
    while True:
        canvas.Clear()

        graphics.DrawText(canvas, font, 2, 10, white, "HELLO")
        graphics.DrawText(canvas, font, 2, 22, white, "HOCKEY")

        canvas = matrix.SwapOnVSync(canvas)

        time.sleep(0.1)

finally:
    matrix.Clear()