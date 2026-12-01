import configparser
from datetime import datetime

import pandas as pd
import requests
from bs4 import BeautifulSoup

config = configparser.ConfigParser()


def pullDataSettings():
    config.read('config.ini')
    NHL = config.get('Teams', 'NHL', fallback="none")
    NCAA = config.get('Teams', 'NCAA', fallback="none")
    clock = config.get('Clock', 'format', fallback="12")
    return NHL, NCAA, clock


def displaySettings():
    config.read('config.ini')
    width = config.getint('Display Settings', 'Width', fallback="64")
    height = config.getint('Display Settings', 'Height', fallback="32")
    chip = config.get('Display Settings', 'Chip', fallback="adafruit-hat")
    return width, height, chip


# if there is a game, return the teams, the score, and the period
def gameFormatToday(x):
    # x is df
    gameday = False
    settings = pullDataSettings()
    today = datetime.today().strftime("%Y-%m-%d")
    teams = [settings[0], settings[1]]
    mask = x['home_team'].isin(teams) | x['away_team'].isin(teams)
    filtered1 = x[mask]
    # filtered 1 is now a list of games with your teams
    mask2 = x['game_date'] == today
    if mask2.any():
        gameday = True
        return x.loc[mask2 & mask, [
            "Today"
            "league",
            "away_team",
            "away_score",
            "home_team",
            "home_score",
            "period",
            "time_remaining",
            "game_state"
        ]].to_dict("records")
    else:
        return "No Game Today"


def previousGame(x):
    settings = pullDataSettings()
    today = datetime.today().strftime("%Y-%m-%d")
    teams = [settings[0], settings[1]]
    mask = mask = x['home_team'].isin(teams) | x['away_team'].isin(teams)
    mask2 = x['game_date'] < today
    if mask2.any():
        return x.loc[mask2 & mask, [
            "Previous"
            "league",
            "away_team",
            "away_score",
            "home_team",
            "home_score",
            "period",
            "time_remaining",
            "game_state"
        ]].to_dict("records")
    else:
        return "none"


def getNextGames(x):
    today = datetime.now().strftime("%Y-%m-%d")
    games = []
    settings = pullDataSettings()
    teams = [settings[0], settings[1]]
    for team in teams:
        # Filter for the individual favorite team
        mask1 = (
                (x["away_team"] == team) |
                (x["home_team"] == team)
        )

        # Filter for future games
        mask2 = x["game_date"] > today

        # Select the next game
        next_game = x.loc[mask1 & mask2].sort_values(
            "game_date", ascending=True
        ).head(1)

        games.extend(next_game.to_dict("records"))

    return games
