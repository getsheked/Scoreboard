
import threading
import requests
import pandas as pd
import copy

from bs4 import BeautifulSoup

from settings import pullDataSettings
from teams import abbreviateTeam

# API and website URLs
NHL_URL = "https://api-web.nhle.com/v1/standings/now"
NCAA_URL = "https://www.collegehockeynews.com/reports/standings.php"

# Shared standings data
standings_lock = threading.Lock()
standings_data = {
    "NHL": [],
    "NCAA": []
}


def fillnhlstandings():

    standings = []

    response = requests.get(NHL_URL, timeout=5)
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
            "division_rank": team.get("divisionSequence", 0),
            "conference_rank": team.get("conferenceSequence", 0),
            "league_rank": team.get("leagueSequence", 0)
        })

    return pd.DataFrame(standings)


def fillcollegestandings():

    standings = []

    response = requests.get(NCAA_URL, timeout=5)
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

        independent = conference == "Independents"
        expected = 21 if independent else 22

        if len(values) != expected:
            continue

        if not values[2].isdigit():
            continue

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
            "games_played": values[10 + offset],
            "wins": values[11 + offset],
            "losses": values[12 + offset],
            "ties": values[13 + offset],
            "goals_for": values[19 + offset],
            "goals_against": values[20 + offset]
        })

    df = pd.DataFrame(standings).drop_duplicates()

    for column in df.columns:
        if column not in ["league", "conference", "team"]:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

    return df


def groupStandings(df, league):

    groups = []

    if df.empty:
        return groups

    if league == "NHL":
        group_column = "division"
        rank_column = "division_rank"

    else:
        group_column = "conference"
        rank_column = "conference_rank"

    for name, teams in df.groupby(group_column):

        teams = teams.sort_values(rank_column)

        groups.append({
            "league": league,
            "name": name,
            "teams": teams.to_dict("records")
        })

    return groups


def updateStandings():

    # Update each league independently so a failed
    # request does not prevent the other from updating.

    for league, fetch in [
        ("NHL", fillnhlstandings),
        ("NCAA", fillcollegestandings)
    ]:

        try:
            df = fetch()

            if df.empty:
                print(f"No {league} standings retrieved")
                continue

            groups = groupStandings(df, league)

            with standings_lock:
                standings_data[league] = groups

            print(f"{league} standings updated: {len(df)} teams")

        except Exception as error:
            print(f"Error updating {league} standings:", error)


def getStandings(favorites_only=True):

    with standings_lock:
        groups = copy.deepcopy(
            standings_data["NCAA"] +
            standings_data["NHL"]
        )

    if not favorites_only:
        return groups

    NHL, NCAA, clock = pullDataSettings()

    favorites = {
        "NHL": NHL.strip(),
        "NCAA": NCAA.strip()
    }

    filtered = []

    for group in groups:

        league = group["league"]

        # Skip independent standings
        if group["name"] == "Independents":
            continue

        favorite = favorites.get(league, "")

        # Skip leagues without a configured favorite
        if favorite.lower() in ["none", ""]:
            continue

        favorite = abbreviateTeam(favorite).upper()

        # Check if the group contains a favorite team
        if any(
            abbreviateTeam(team["team"]).upper() == favorite
            for team in group["teams"]
        ):
            filtered.append(group)

    return filtered


def standingsLoop(stop_event, interval=300):

    while not stop_event.is_set():

        updateStandings()

        stop_event.wait(interval)


# Test standings without running the LED matrix
if __name__ == "__main__":

    updateStandings()

    for group in getStandings():

        print()
        print(group["league"], group["name"])
        print("=" * 60)

        for team in group["teams"]:

            print(
                team["team"],
                team["wins"],
                team["losses"],
                team.get("ot_losses", team.get("ties", 0)),
                team["points"]
            )
