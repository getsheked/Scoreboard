#this runs everything

import re
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os
import GameSheetFill as fill
import pullFromDF as pull

while True:
    try:
        os.system("cls" if os.name == "nt" else "clear")
        college_df = fill.fillNCAAscores()
        nhl_df=fill.fillnhl()

        df=pd.concat([college_df,nhl_df],ignore_index=True)
        df = df.sort_values(by=["game_date", "league", "away_team"]).reset_index(drop=True)
        print("\nRefreshing in 10 seconds...")
        print(pull.gameFormatToday(df))
        print(pull.nextGame(df))
        print(pull.previousGame(df))
    except requests.RequestException as error:
        print("Error retrieving scores:", error)

    time.sleep(10)


