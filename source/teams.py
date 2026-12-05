TEAM_ABBREVIATIONS = {
    # Hockey East
    "Maine": "ME",
    "Boston College": "BC",
    "Boston University": "BU",
    "Boston U.": "BU",
    "Connecticut": "UCONN",
    "Massachusetts": "UMASS",
    "Mass.-Lowell": "UML",
    "New Hampshire": "UNH",
    "Northeastern": "NU",
    "Providence": "PROV",
    "Vermont": "UVM",
    "Merrimack": "MC",

    # Big Ten
    "Minnesota": "MINN",
    "Michigan": "MICH",
    "Michigan State": "MSU",
    "Ohio State": "OSU",
    "Penn State": "PSU",
    "Notre Dame": "ND",
    "Wisconsin": "WISC",

    # NCHC
    "North Dakota": "UND",
    "Denver": "DU",
    "Colorado College": "CC",
    "Minnesota Duluth": "UMD",
    "St. Cloud State": "SCSU",
    "Western Michigan": "WMU",
    "Miami": "Miami",
    "Omaha": "UNO",
    "Arizona State": "ASU",
}


def abbreviateTeam(team):
    team = str(team).strip()

    return TEAM_ABBREVIATIONS.get(
        team, team[:6].upper()
    )