import configparser
from datetime import datetime
from pathlib import Path

import pandas as pd

config = configparser.ConfigParser()
config.read(Path(__file__).parent / "config.ini")


def pullDataSettings():
    NHL = config.get("Teams", "NHL", fallback="none")
    NCAA = config.get("Teams", "NCAA", fallback="none")
    clock = config.get("Clock", "Format", fallback="12")

    return NHL, NCAA, clock


def displaySettings():
    width = config.getint(
        "Display Settings", "Width", fallback=64
    )
    height = config.getint(
        "Display Settings", "Height", fallback=32
    )
    chip = config.get(
        "Display Settings", "Chip", fallback="adafruit-hat"
    )

    return width, height, chip


def refreshSettings():
    scores = config.getfloat(
        "Refresh", "Scores", fallback=10
    )
    display = config.getfloat(
        "Refresh", "Display", fallback=0.1
    )
    rotation = config.getfloat(
        "Refresh", "Rotation", fallback=5
    )

    return scores, display, rotation


def standingsRotationSettings():
    return config.getfloat(
        "Refresh", "StandingsRotation", fallback=2
    )


def getFavoriteTeams():
    NHL, NCAA, clock = pullDataSettings()

    return [
        team.strip() for team in [NHL, NCAA]
        if team.strip().lower() not in ["none", ""]
    ]


def gameFormatToday(x):
    today = datetime.now().strftime("%Y-%m-%d")
    teams = getFavoriteTeams()

    mask1 = (
            x["away_team"].isin(teams) |
            x["home_team"].isin(teams)
    )

    mask2 = x["game_date"] == today

    return x.loc[mask1 & mask2].to_dict("records")


def previousGame(x):
    today = datetime.now().strftime("%Y-%m-%d")
    games = []

    for team in getFavoriteTeams():
        mask1 = (
                (x["away_team"] == team) |
                (x["home_team"] == team)
        )

        mask2 = x["game_date"] < today

        mask3 = x["game_state"].str.startswith(
            "Final", na=False
        )

        previous = x.loc[
            mask1 & mask2 & mask3
            ].sort_values(
            "game_date", ascending=False
        ).head(1)

        games.extend(previous.to_dict("records"))

    return pd.DataFrame(games).drop_duplicates().to_dict("records")


def getNextGames(x):
    today = datetime.now().strftime("%Y-%m-%d")
    games = []

    for team in getFavoriteTeams():
        mask1 = (
                (x["away_team"] == team) |
                (x["home_team"] == team)
        )

        mask2 = x["game_date"] > today

        upcoming = x.loc[
            mask1 & mask2
            ].sort_values(
            "game_date", ascending=True
        ).head(1)

        games.extend(upcoming.to_dict("records"))

    return pd.DataFrame(games).drop_duplicates().to_dict("records")
