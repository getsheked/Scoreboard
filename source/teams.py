import re

TEAM_ABBREVIATIONS = {
    "MIN": "MIN",
    "NJD": "NJ",
    "TBL": "TB",
    "LAK": "LA",
    "SJS": "SJ",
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
    'RIT':"RIT",
    'Canisius':"CAN",
    'Sacred Heart': "SHU",
    'Air Force':"USAFA",
    'Holy Cross':"H CROSS",
    'Robert Morris':"RMU",
    "Niagara":"NIAG",
    'Army':"Army",
    'Bentley':"BENT",






}

def normalizeTeam(team):
    return re.sub(r"[^a-z0-9]", "", str(team).lower())


def abbreviateTeam(team):
    team = str(team).strip()
    normalized = normalizeTeam(team)

    for name, abbreviation in TEAM_ABBREVIATIONS.items():
        if normalizeTeam(name) == normalized:
            return abbreviation

    print(f"Unrecognized team: {team!r}")

    return team[:8].upper()