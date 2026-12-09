from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageOps
from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics

from settings import displaySettings, pullDataSettings
from teams import abbreviateTeam

FONT_DIR = Path(__file__).parent / "fonts"

WHITE = graphics.Color(255, 255, 255)
GREEN = graphics.Color(0, 255, 0)
YELLOW = graphics.Color(255, 180, 0)
RED = graphics.Color(255, 0, 0)
GRAY = graphics.Color(128, 128, 128)
BLACK = graphics.Color(0, 0, 0)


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
    xsmall = graphics.Font()
    xsmall.LoadFont(str(FONT_DIR / "4x6.bdf"))
    small = graphics.Font()
    small.LoadFont(str(FONT_DIR / "5x7.bdf"))
    large = graphics.Font()
    large.LoadFont(str(FONT_DIR / "6x10.bdf"))

    return xsmall, small, large


def drawClock(canvas, fonts):
    xmall, small, large = fonts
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
    xsmall, small, large = fonts

    league = game["league"]

    away_score = str(game["away_score"])
    home_score = str(game["home_score"])

    width = canvas.width
    middle = width // 2

    status = str(game["game_state"])

    status_color = YELLOW
    away_color = WHITE
    home_color = WHITE

    # Live game status
    if status == "Live":
        status = (
            f"P{game['period']} "
            f"{game['time_remaining']}"
        )
        status_color = GREEN

    # Highlight winning score
    elif status.startswith("Final"):
        try:
            if int(away_score) > int(home_score):
                away_color = GREEN
            elif int(home_score) > int(away_score):
                home_color = GREEN
        except ValueError:
            pass

    # Game status
    drawCenteredText(
        canvas, small, middle, 4,
        status_color, status
    )

    # Outside logos
    drawLogo(
        canvas, league, game["away_team"],
        10, 17, 18
    )

    drawLogo(
        canvas, league, game["home_team"],
        width - 10, 17, 18
    )

    # Inside scores
    drawCenteredText(
        canvas, large, middle - 8, 17,
        away_color, away_score
    )

    drawCenteredText(
        canvas, large, middle + 8, 17,
        home_color, home_score
    )

    # Score separator
    drawCenteredText(
        canvas, xsmall, middle, 17,
        GRAY, "-"
    )

    # Away and home labels
    drawCenteredText(
        canvas, xsmall, 10, 29,
        GRAY, "AWAY"
    )

    drawCenteredText(
        canvas, xsmall, width - 10, 29,
        GRAY, "HOME"
    )


def drawUpcoming(canvas, fonts, game):
    xsmall, small, large = fonts

    league = game["league"]

    away_team = abbreviateTeam(game["away_team"])
    home_team = abbreviateTeam(game["home_team"])

    width = canvas.width
    middle = width // 2

    away_center = width // 4
    home_center = width * 3 // 4

    date = str(game["game_date"])[5:10]
    # graphics.DrawText(
    #    canvas, font, x, y, color, text
    # )
    # Header

    logo_size = 20

    drawLogo(
        canvas, league, game["away_team"],
        16, 16, logo_size
    )

    drawLogo(
        canvas, league, game["home_team"],
        48, 16, logo_size
    )

    drawCenteredText(canvas, xsmall, 5, 4, GREEN, f"NEXT {date}")
    # Team names
    drawVerticalText(canvas, xsmall, 2, 20, WHITE, away_team[:6])
    drawVerticalText(canvas, xsmall, 62, 20, WHITE, home_team[:6])

    drawCenteredText(canvas, xsmall, 47, 4, GREEN, str(game["game_state"])[:12])


def drawStandings(canvas, fonts, group):
    xsmall, small, large = fonts

    league = group["league"]
    name = group["name"]
    teams = group["teams"]

    width = canvas.width

    # Conference and division abbreviations
    names = {
        "Atlantic Hockey": "AHA",
        "Hockey East": "H EAST",
        "Independents": "IND",
        "Metropolitan": "METRO",
        "Atlantic": "ATL",
        "Central": "CENTRAL",
        "Pacific": "PACIFIC",
        "Big Ten": "BIG TEN",
        "CCHA": "CCHA",
        "ECAC": "ECAC",
        "NCHC": "NCHC"
    }

    if league == "NCAA":
        drawLogo(
            canvas, "Conferences", name,
            44, 19, 25
        )
    else:
        drawLogo(
            canvas, "NHL", "NHL",
            44, 19, 25
        )

    title = names.get(name, name.upper())

    drawCenteredText(
        canvas, xsmall, 20, 4,
        YELLOW, title[:9]
    )

    for i, team in enumerate(teams[:4]):

        y = 13 + (i * 6)

        if league == "NHL":
            rank = team.get("division_rank", i + 1)
        else:
            rank = team.get("conference_rank", i + 1)

        team_name = abbreviateTeam(team["team"])
        points = str(team.get("points", ""))

        color = GREEN if rank == 1 else WHITE

        graphics.DrawText(
            canvas, xsmall, 0, y,
            GRAY, str(rank)
        )

        graphics.DrawText(
            canvas, xsmall, 10, y,
            color, team_name[:8]
        )

        points_width = sum(
            xsmall.CharacterWidth(ord(char))
            for char in points
        )

        graphics.DrawText(
            canvas, xsmall,
            width - points_width, y,
            WHITE, points
        )


LOGO_DIR = Path(__file__).resolve().parent.parent / "logos"


@lru_cache(maxsize=256)
def loadLogo(league, team, size=16):
    if league.upper() == "CONFERENCES":
        path = LOGO_DIR / "Conferences" / f"{team}.png"
    else:
        team = abbreviateTeam(team)
        path = LOGO_DIR / league.upper() / f"{team}.png"

    if not path.exists():
        return None

    with Image.open(path) as source:
        image = source.convert("RGBA")
    bbox = image.getchannel("A").getbbox()

    if bbox is None:
        return None

    image = image.crop(bbox)

    scale = min(
        size / image.height,
        30 / image.width
    )

    new_width = max(1, round(image.width * scale))
    new_height = max(1, round(image.height * scale))

    image = image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    image = image.resize(
        (new_width, size),
        Image.Resampling.LANCZOS
    )

    background = Image.new("RGB", image.size, (0, 0, 0))
    background.paste(image, (0, 0), image)

    return background


def drawLogo(canvas, league, team, center_x, center_y, size=16):
    logo = loadLogo(league, team, size)

    if logo is not None:
        x = center_x - logo.width // 2
        y = center_y - logo.height // 2

        canvas.SetImage(logo, x, y)


def drawVerticalText(canvas, font, center_x, center_y,
                     color, text, spacing=0):
    text = str(text).upper()

    step = font.height + spacing

    start_y = center_y - ((len(text) - 1) * step) // 2

    for i, char in enumerate(text):
        drawCenteredText(
            canvas, font,
            center_x,
            start_y + (i * step),
            color, char
        )


def drawCenteredText(canvas, font, center_x,
                     center_y, color, text):
    text = str(text)

    text_width = sum(
        font.CharacterWidth(ord(char))
        for char in text
    )

    x = center_x - text_width // 2
    y = center_y + font.baseline - font.height // 2

    graphics.DrawText(
        canvas, font, x, y, color, text
    )
