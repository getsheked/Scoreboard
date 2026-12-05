import re

TEAM_ABBREVIATIONS = {
    "MIN": "MIN",
    "NJD": "NJ",
    "TBL": "TB",
    "LAK": "LA",
    "SJS": "SJ",
    # Hockey East
    "Boston College": "BC",
    "Boston University": "BU",
    "Boston U.": "BU",
    "Connecticut": "UCONN",
    "Massachusetts": "UMASS",
    "Mass.-Lowell": "UML",
    "New Hampshire": "UNH",
    "Northeastern": "NU",
    "Providence": "PROV",
    "Merrimack": "MC",

    # Big Ten
    "Minnesota": "MINN",
    "Michigan": "Michigan",
    "Michigan State": "Mich St.",
    "Ohio State": "OSU",
    "Penn State": "Penn St.",
    "Notre Dame": "ND",
    "Wisconsin": "WISC",

    # NCHC
    "North Dakota": "N. Dakota",
    "Colorado College": "CC",
    "Minnesota Duluth": "UMD",
    "St. Cloud State": "SCSU",
    "Western Michigan": "West. MI",
    "Miami": "Miami",
    "Arizona State": "ASU",
    'RIT':"RIT",
    'Sacred Heart': "SHU",
    'Air Force':"USAFA",
    'Holy Cross':"H Cross",
    'Robert Morris':"RMU",
    'Army':"Army",
    "St Thomas":"St Thom",
    "Augustana": "AUG",
    "Bemidji State":"Bemidji",
    "Bowling Green":"Bowling",
    "Ferris State": "Ferris",
    "Lake Superior State": "LSSU",
    "Michigan Tech": "MI Tech",
    "Minnesota State": "Mankato",
    "Northern Michigan": "North. MI",

    "Clarkson": "Clarkson",
    "Dartmouth":"Dart.",
    "Quinnipiac":"Quinn",
    "St. Lawrence":"SLU",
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

    return team[:7].upper()