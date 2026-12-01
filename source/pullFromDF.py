import configparser
import re
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os

config = configparser.ConfigParser()

def pullDataSettings():
    config.read('config.ini')
    NHL=config.get('Teams','NHL',fallback="none")
    NCAA=config.get('Teams','NCAA',fallback="none")
    clock=config.get('Clock','format',fallback="12")
    return NHL,NCAA,clock

def displaySettings():
    config.read('config.ini')
    width=config.getint('Display Settings','Width',fallback="64")
    height=config.getint('Display Settings','Height',fallback="32")
    chip=config.get('Display Settings','Chip',fallback="adafruit-hat")
    return width,height,chip

#if there is a game, return the teams, the score, and the period
def gameFormat(x):
    #x is df
    settings=pullDataSettings()
    today=datetime.today().strftime("%Y-%m-%d")
    if x[(x['game_date']==today) & x(['home_team'] or x(['away_team'])==settings[1] or settings[2])]:
        df2 = x[(x['game_date'] == today) & x(['home_team'] or x(['away_team']) == settings[1] or settings[2])]
    return df2

