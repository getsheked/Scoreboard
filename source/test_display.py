from rgbmatrix import RGBMatrix, RGBMatrixOptions
import time

options = RGBMatrixOptions()
options.rows = 32
options.cols = 64
options.chain_length = 1
options.parallel = 1
options.hardware_mapping = "adafruit-hat"
options.gpio_slowdown = 2
options.brightness = 50
options.drop_privileges = False

matrix = RGBMatrix(options=options)

canvas = matrix.CreateFrameCanvas()

try:
    while True:
        canvas.Fill(255, 0, 0)
        canvas = matrix.SwapOnVSync(canvas)
        time.sleep(1)
finally:
    matrix.Clear()