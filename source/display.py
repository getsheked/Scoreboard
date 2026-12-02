from datetime import datetime
from pathlib import Path

from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics

from settings import displaySettings, pullDataSettings, config

FONT_DIR = Path(__file__).parent / "fonts"

WHITE = graphics.Color(255, 255, 255)
GREEN = graphics.Color(0, 255, 0)
YELLOW = graphics.Color(255, 180, 0)
RED = graphics.Color(255, 0, 0)


def initMatrix():
    width, height, chip = displaySettings()

    options = RGBMatrixOptions()

    options.rows = height
    options.cols = width
    options.chain_length = 1
    options.parallel = 1
    options.hardware_mapping = chip

    options.brightness = 50
    options.gpio_slowdown = 3
    options.pwm_bits = 7
    options.pwm_lsb_nanoseconds = 130
    options.show_refresh_rate = True
    options.drop_privileges = False

    return RGBMatrix(options=options)

def loadFonts():
    small = graphics.Font()
    small.LoadFont(str(FONT_DIR / "5x7.bdf"))

    large = graphics.Font()
    large.LoadFont(str(FONT_DIR / "6x10.bdf"))

    return small, large


def drawClock(canvas, fonts):
    small, large = fonts
    now = datetime.now()

    NHL, NCAA, clock = pullDataSettings()

    if clock == "12":
        current_time = now.strftime("%I:%M %p").lstrip("0")
    else:
        current_time = now.strftime("%H:%M")

    graphics.DrawText(
        canvas, small, 2, 8, WHITE,
        now.strftime("%A")
    )

    graphics.DrawText(
        canvas, large, 2, 21, WHITE,
        current_time
    )

    graphics.DrawText(
        canvas, small, 2, 31, WHITE,
        now.strftime("%b %d")
    )


def drawGame(canvas, fonts, game):
    small, large = fonts

    away = str(game["away_team"])
    home = str(game["home_team"])

    away_score = str(game["away_score"])
    home_score = str(game["home_score"])

    status = str(game["game_state"])

    if status == "Live":
        status = (
            f"P{game['period']} "
            f"{game['time_remaining']}"
        )

    graphics.DrawText(
        canvas, small, 0, 7, YELLOW, status
    )

    graphics.DrawText(
        canvas, small, 0, 19, WHITE, away[:9]
    )

    graphics.DrawText(
        canvas, small, 0, 31, WHITE, home[:9]
    )

    graphics.DrawText(
        canvas, large, 50, 19, WHITE, away_score
    )

    graphics.DrawText(
        canvas, large, 50, 31, WHITE, home_score
    )


def drawUpcoming(canvas, fonts, game):
    small, large = fonts

    graphics.DrawText(
        canvas, small, 0, 7, YELLOW, "UP NEXT"
    )

    graphics.DrawText(
        canvas, small, 0, 15, WHITE,
        str(game["away_team"])[:12]
    )

    graphics.DrawText(
        canvas, small, 0, 23, WHITE,
        str(game["home_team"])[:12]
    )

    graphics.DrawText(
        canvas, small, 0, 31, GREEN,
        str(game["game_state"])[:12]
    )
