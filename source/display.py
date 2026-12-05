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

    away_team = abbreviateTeam(game["away_team"])
    home_team = abbreviateTeam(game["home_team"])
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
        canvas, small, 0, 19, WHITE, away_team
    )

    graphics.DrawText(
        canvas, small, 0, 31, WHITE, home_team
    )

    graphics.DrawText(
        canvas, large, 50, 19, WHITE, away_score
    )

    graphics.DrawText(
        canvas, large, 50, 31, WHITE, home_score
    )
    drawLogo(
        canvas,
        game["league"],
        game["away_team"],
        0, 0, 16
    )

    drawLogo(
        canvas,
        game["league"],
        game["home_team"],
        canvas.width - 16, 0, 16
    )


def drawUpcoming(canvas, fonts, game):
    small, large = fonts
    away_team = abbreviateTeam(game["away_team"])
    home_team = abbreviateTeam(game["home_team"])
    graphics.DrawText(
        canvas, small, 0, 7, RED, "UP NEXT"
    )

    graphics.DrawText(
        canvas, small, 0, 15, WHITE,
        str(away_team)
    )

    graphics.DrawText(
        canvas, small, 0, 23, WHITE,
        str(home_team)[:12]
    )

    graphics.DrawText(
        canvas, small, 0, 31, GREEN,
        str(game["game_state"])[:12]
    )
    graphics.DrawText(
        canvas, small, 40, 7, RED,
        str(game["game_date"])[5:12]
    )


def drawStandings(canvas, fonts, group):
    small, large = fonts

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

    # Draw up to three teams
    for i, team in enumerate(teams[:3]):

        y = 15 + (i * 8)

        if league == "NHL":
            rank = team.get("division_rank", i + 1)
        else:
            rank = team.get("conference_rank", i + 1)

        team_name = abbreviateTeam(team["team"])
        points = str(team.get("points", ""))

        color = green if rank == 1 else white

        graphics.DrawText(
            canvas, small, 0, y, gray, str(rank)
        )

        graphics.DrawText(
            canvas, small, 10, y, color, team_name
        )

        graphics.DrawText(
            canvas, small,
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
