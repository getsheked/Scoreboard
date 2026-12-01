#this runs everything

import re
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os
import GameSheetFill as fill


while True:
    try:
        os.system("cls" if os.name == "nt" else "clear")
        college_df = fill.fillNCAAscores()
        nhl_df=fill.fillnhl()

        df=pd.concat([college_df,nhl_df],ignore_index=True)
        df = df.sort_values(by=["game_date", "league", "away_team"]).reset_index(drop=True)

        print("HOCKEY SCORES")
        print(datetime.now().strftime("%B %d, %Y - %I:%M:%S %p"))
        print("=" * 100)

        print(df.to_string(index=False))

        # Save latest scores
        df.to_csv("live_hockey_scores.csv", index=False)

        print("\nRefreshing in 10 seconds...")

    except requests.RequestException as error:
        print("Error retrieving scores:", error)

    time.sleep(10)


