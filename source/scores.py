import re
import threading
import traceback
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from bs4 import BeautifulSoup

from settings import gameFormatToday, getNextGames, previousGame
from settings import pullDataSettings

scoreboard = {
    "today": [],
    "upcoming": [],
    "previous": [],
    "last_update": None
}
data_lock = threading.Lock()


def fillNCAAscores():
    urlcollege = "https://www.collegehockeynews.com/schedules/list"
    games = []
    response = requests.get(urlcollege, timeout=5)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")

    game_date = datetime.now().strftime("%Y-%m-%d")
    for row in soup.find_all("tr"):

        row_text = row.get_text(" ", strip=True)
        date_match = re.search(r"([A-Za-z]+, [A-Za-z]+ \d{1,2}, \d{4})", row_text)
        if date_match:
            game_date = datetime.strptime(date_match.group(1), "%A, %B %d, %Y").strftime("%Y-%m-%d")
            continue

        cells = row.find_all("td")
        values = [c.get_text(strip=True) for c in cells]
        if len(values) < 6:
            continue
        away_team = values[0]
        away_score = values[1]
        home_team = values[3]
        home_score = values[4]
        status = values[5]

        period = ''
        time_remaining = ''

        match = re.search(r"Per\.\s*(\d+)\s*(\d+:\d+)", status)
        start_match = re.search(r"\b\d{1,2}:\d{2}\s*(?:ET|CT|MT|PT|AT|HT)\b", " ".join(values[5:]))

        if match:
            period = match.group(1)
            time_remaining = match.group(2)
            game_state = "Live"
        elif status.startswith("Final"):
            game_state = status
        elif start_match:
            game_state = start_match.group()
        elif "Intermission" in status:
            game_state = "Intermission"
        else:
            game_state = status

        game_state = convertCollegeTime(game_date, game_state)

        games.append({
            "league": "NCAA",
            "game_date": game_date,
            "away_team": away_team,
            "away_score": away_score,
            "home_team": home_team,
            "home_score": home_score,
            "period": period,
            "time_remaining": time_remaining,
            "game_state": game_state
        })

    return pd.DataFrame(games).drop_duplicates()


def fillcollegestandings():
    url = "https://www.collegehockeynews.com/reports/standings.php"
    standings = []

    response = requests.get(url, timeout=5)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    conferences = [
        "Atlantic Hockey",
        "Big Ten",
        "CCHA",
        "ECAC",
        "Hockey East",
        "NCHC",
        "Independents"
    ]

    conference = ""
    rank = 0

    for element in soup.find_all(["a", "tr"]):

        if element.name == "a":
            text = element.get_text(strip=True)

            if text in conferences:
                conference = text
                rank = 0

            continue

        cells = element.find_all("td", recursive=False)
        values = [c.get_text(strip=True) for c in cells]

        if not conference:
            continue

        # Independents have one fewer conference column
        independent = conference == "Independents"
        expected = 21 if independent else 22

        if len(values) != expected:
            continue

        # Skip header rows
        if not values[2].isdigit():
            continue

        # Handle tied rankings
        if values[0].isdigit():
            rank = int(values[0])

        offset = -1 if independent else 0

        standings.append({
            "league": "NCAA",
            "conference": conference,
            "conference_rank": rank,
            "team": values[1],

            "conference_games": values[2],
            "points": values[3],
            "point_percentage": values[4],

            "conference_rw": values[5],
            "conference_rl": values[6],
            "conference_ow": "" if independent else values[7],
            "conference_ol": "" if independent else values[8],

            "games_played": values[10 + offset],
            "wins": values[11 + offset],
            "losses": values[12 + offset],
            "ties": values[13 + offset],

            "regulation_wins": values[15 + offset],
            "regulation_losses": values[16 + offset],
            "ot_wins": values[17 + offset],
            "ot_losses": values[18 + offset],

            "goals_for": values[19 + offset],
            "goals_against": values[20 + offset],
            "adjusted_win_percentage": values[21 + offset]
        })

    df = pd.DataFrame(standings).drop_duplicates()

    # Convert numerical columns from strings to numbers
    for column in df.columns:
        if column not in ["league", "conference", "team"]:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

    return df


def fillnhl():
    urlnhl = "https://api-web.nhle.com/v1/scoreboard/now"
    games = []

    response = requests.get(urlnhl, timeout=5)
    response.raise_for_status()
    data = response.json()

    for day in data.get("gamesByDate", []):
        for game in day.get("games", []):

            away_team = game["awayTeam"].get("abbrev", "")
            away_score = game["awayTeam"].get("score", "")

            home_team = game["homeTeam"].get("abbrev", "")
            home_score = game["homeTeam"].get("score", "")

            status = game.get("gameState", "")
            clock = game.get("clock", {})

            local_start = pd.to_datetime(
                game["startTimeUTC"], utc=True
            ).to_pydatetime().astimezone()

            game_date = local_start.strftime("%Y-%m-%d")

            period = ""
            time_remaining = ""

            if status in ["LIVE", "CRIT"]:

                period = game.get("periodDescriptor", {}).get("number", "")
                time_remaining = clock.get("timeRemaining", "")

                if clock.get("inIntermission", False):
                    game_state = "Intermission"
                    time_remaining = ""
                else:
                    game_state = "Live"

            elif status in ["FINAL", "OFF"]:
                game_state = "Final"

            elif status in ["FUT", "PRE"]:
                game_state = local_start.strftime("%I:%M %p %Z")

            else:
                game_state = status

            games.append({
                "league": "NHL",
                "game_date": game_date,
                "away_team": away_team,
                "away_score": away_score,
                "home_team": home_team,
                "home_score": home_score,
                "period": period,
                "time_remaining": time_remaining,
                "game_state": game_state
            })

    return pd.DataFrame(games).drop_duplicates()


def fillnhlstandings():
    url = "https://api-web.nhle.com/v1/standings/now"
    standings = []

    response = requests.get(url, timeout=5)
    response.raise_for_status()
    data = response.json()

    for team in data.get("standings", []):
        standings.append({
            "league": "NHL",
            "team": team.get("teamAbbrev", {}).get("default", ""),
            "conference": team.get("conferenceName", ""),
            "division": team.get("divisionName", ""),
            "games_played": team.get("gamesPlayed", 0),
            "wins": team.get("wins", 0),
            "losses": team.get("losses", 0),
            "ot_losses": team.get("otLosses", 0),
            "points": team.get("points", 0),
            "point_percentage": team.get("pointPctg", 0),
            "goals_for": team.get("goalFor", 0),
            "goals_against": team.get("goalAgainst", 0),
            "goal_differential": team.get("goalDifferential", 0),
            "division_rank": team.get("divisionSequence", ""),
            "conference_rank": team.get("conferenceSequence", ""),
            "league_rank": team.get("leagueSequence", ""),
            "streak": (
                    team.get("streakCode", "") +
                    str(team.get("streakCount", ""))
            )
        })

    return pd.DataFrame(standings)


def fillallscores():
    ncaa = fillNCAAscores()
    nhl = fillnhl()

    return pd.concat(
        [ncaa, nhl],
        ignore_index=True
    ).drop_duplicates()


def updateScores():
    global scoreboard

    x = fillallscores()

    new_data = {
        "today": gameFormatToday(x),
        "upcoming": getNextGames(x),
        "previous": previousGame(x),
        "last_updated": datetime.now()
    }

    with data_lock:
        scoreboard = new_data


def convertCollegeTime(game_date, game_time):
    timezones = {
        "ET": "America/New_York",
        "CT": "America/Chicago",
        "MT": "America/Denver",
        "PT": "America/Los_Angeles",
        "AT": "America/Anchorage",
        "AKT": "America/Anchorage"
    }

    match = re.fullmatch(
        r"(\d{1,2}:\d{2})\s*(AM|PM)?\s*([A-Z]+)",
        game_time.strip().upper()
    )

    if not match:
        return game_time

    time, meridiem, timezone = match.groups()

    if timezone not in timezones:
        return game_time

    # Assume PM if AM/PM is not provided
    meridiem = meridiem or "PM"

    game_datetime = datetime.strptime(
        f"{game_date} {time} {meridiem}",
        "%Y-%m-%d %I:%M %p"
    )

    game_datetime = game_datetime.replace(
        tzinfo=ZoneInfo(timezones[timezone])
    )

    local_time = game_datetime.astimezone()

    _, _, clock = pullDataSettings()

    if clock == "12":
        return local_time.strftime("%I:%M %p").lstrip("0")

    return local_time.strftime("%H:%M")


def getScores():
    with data_lock:
        return scoreboard.copy()


def dataLoop(stop_event, refresh_interval=10):
    while not stop_event.is_set():

        try:
            updateScores()

            print("Scores updated successfully")

        except Exception as e:
            print(f"Error updating scores: {e}")

            stop_event.wait(refresh_interval)
        except Exception as e:
            print(f"Error updating scores: {e}")
            traceback.print_exc()
