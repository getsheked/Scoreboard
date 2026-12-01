import re
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os


#def displayControl(x):
    ## [{'league': 'NHL', 'away_team': 'MIN', 'away_score': '', 'home_team': 'ANA', 'home_score': '', 'period': '', 'time_remaining': '', 'game_state': '10:00 PM EST'}]