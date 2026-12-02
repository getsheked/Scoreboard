import re
import threading
import traceback
from datetime import datetime

import pandas as pd
import requests
from bs4 import BeautifulSoup

from settings import gameFormatToday, getNextGames, previousGame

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
