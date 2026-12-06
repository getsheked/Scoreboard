from datetime import datetime
from functools import lru_cache
from pathlib import Path

from PIL import Image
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
    xmall, small, large = fonts

    league = game["league"]

    away_team = abbreviateTeam(game["away_team"])
    home_team = abbreviateTeam(game["home_team"])

    away_score = str(game["away_score"])
    home_score = str(game["home_score"])

    width = canvas.width
    middle = width // 2

    status = str(game["game_state"])

    if status == "Live":
        status = (
            f"P{game['period']} "
            f"{game['time_remaining']}"
        )

    # Game status
    graphics.DrawText(
        canvas, small, status[:width // 5],
        middle, 7, YELLOW
    )

    # Away team logo
    drawLogo(
        canvas, league, game["away_team"],
        1, 9, 14
    )

    # Home team logo
    drawLogo(
        canvas, league, game["home_team"],
        middle + 1, 9, 14
    )

    # Away score
    drawCenteredText(
        canvas, large, away_score,
        middle - 8, 21, WHITE,
    )

    # Home score
    drawCenteredText(
        canvas, large, home_score,
        width - 8, 21, WHITE,
    )

    # Away team name
    drawCenteredText(
        canvas, small, away_team[:6],
        middle // 2, 31, WHITE
    )

    # Home team name
    drawCenteredText(
        canvas, small, home_team[:6],
        middle + middle // 2, 31, WHITE
    )

    # Vertical divider
    graphics.DrawLine(
        canvas,
        middle, 9,
        middle, 31,
        graphics.Color(60, 60, 60)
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
    #graphics.DrawText(
    #    canvas, font, x, y, color, text
    #)
    # Header
    drawCenteredText(
        canvas, xsmall, 7,7,RED,f"NEXT {date}"
    )

    logo_size = 28

    drawLogo(
        canvas, league, game["away_team"],
        away_center - logo_size // 2, 6, logo_size
    )

    drawLogo(
        canvas, league, game["home_team"],
        home_center - logo_size // 2, 6, logo_size
    )

    # VS indicator
    drawCenteredText(
        canvas, xsmall, "",
        middle, 16, GRAY
    )

    # Team names
    drawCenteredText(canvas,xsmall,away_team[:6],16,30,WHITE)
    drawCenteredText(canvas,xsmall,home_team[:6],48,30,WHITE)


    # Start time
    drawCenteredText(
        canvas, xsmall,
        str(game["game_state"])[:12],
        52, 7, GREEN)


def drawStandings(canvas, fonts, group):
    xsmall, small, large = fonts

    white = graphics.Color(255, 255, 255)
    yellow = graphics.Color(255, 200, 0)
    green = graphics.Color(0, 255, 0)
    gray = graphics.Color(120, 120, 120)

    league = group["league"]
    name = group["name"]
    teams = group["teams"]

    # Shorten conference names
    names = {
        "Atlantic Hockey": "AHA",
        "Hockey East": "H EAST",
        "Independents": "IND",
        "Metropolitan": "METRO",
        "Atlantic": "ATL",
        "Central": "CENTRAL",
        "Pacific": "PACIFIC"
    }

    name = names.get(name, name.upper())

    # Draw header
    title = f"{league} {name}"

    graphics.DrawText(
        canvas, small, 0, 7, yellow, title[:12]
    )

    # Draw up to 4 teams
    for i, team in enumerate(teams[:4]):

        y = 15 + (i * 6)

        if league == "NHL":
            rank = team.get("division_rank", i + 1)
        else:
            rank = team.get("conference_rank", i + 1)

        team_name = abbreviateTeam(team["team"])
        points = str(team.get("points", ""))

        color = green if rank == 1 else white

        graphics.DrawText(
            canvas, xsmall, 0, y, gray, str(rank)
        )

        graphics.DrawText(
            canvas, xsmall, 10, y, color, team_name
        )

        graphics.DrawText(
            canvas, xsmall,
            canvas.width - len(points) * 5,
            y, white, points
        )


LOGO_DIR = Path(__file__).resolve().parent.parent / "logos"


@lru_cache(maxsize=256)
def loadLogo(league, team, size=16):
    team = abbreviateTeam(team)

    path = LOGO_DIR / league.upper() / f"{team}.png"

    if not path.exists():
        return None

    with Image.open(path) as source:
        image = source.convert("RGBA")

    image.thumbnail(
        (size, size),
        Image.Resampling.LANCZOS
    )

    background = Image.new("RGB", (size, size), (0, 0, 0))

    x = (size - image.width) // 2
    y = (size - image.height) // 2

    background.paste(image, (x, y), image)

    return background


def drawLogo(canvas, league, team, x, y, size=16):
    logo = loadLogo(league, team, size)

    if logo is not None:
        canvas.SetImage(logo, x, y)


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


