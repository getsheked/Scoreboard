import re

TEAM_ABBREVIATIONS = {

    # Atlantic Hockey (9 teams)
    "Air Force": "AirForce",
    "Army": "Army",
    "Bentley": "Bentley",
    "Canisius": "Canisius",
    "Holy Cross": "HolyCrss",
    "Niagara": "Niagara",
    "RIT": "RIT",
    "Robert Morris": "RMU",
    "Sacred Heart": "SHU",

    # Big Ten (7 teams)
    "Michigan": "Michigan",
    "Michigan State": "Mich St",
    "Minnesota": "Minn",
    "Notre Dame": "ND",
    "Ohio State": "Ohio St",
    "Penn State": "Penn St",
    "Wisconsin": "Wisc",

    # CCHA (8 teams)
    "Augustana": "Augie",
    "Bemidji State": "Bemidji",
    "Bowling Green": "BGSU",
    "Ferris State": "Ferris",
    "Lake Superior": "LSSU",
    "Michigan Tech": "MichTech",
    "Minnesota State": "Minn St",
    "Northern Michigan": "NMU",

    # ECAC (12 teams)
    "Brown": "Brown",
    "Clarkson": "Clarkson",
    "Colgate": "Colgate",
    "Cornell": "Cornell",
    "Dartmouth": "Dart",
    "Harvard": "Harvard",
    "Princeton": "Princton",
    "Quinnipiac": "Quinn",
    "RPI": "RPI",
    "St. Lawrence": "SLU",
    "Union": "Union",
    "Yale": "Yale",

    # Hockey East (11 teams)
    "Boston College": "BC",
    "Boston University": "BU",
    "Connecticut": "UConn",
    "Maine": "Maine",
    "Massachusetts": "UMass",
    "Mass.-Lowell": "UML",
    "Merrimack": "Merr",
    "New Hampshire": "UNH",
    "Northeastern": "NEU",
    "Providence": "Prov",
    "Vermont": "Vermont",

    # NCHC (10 teams)
    "Arizona State": "ASU",
    "Colorado College": "CC",
    "Denver": "Denver",
    "Miami": "Miami",
    "Minnesota-Duluth": "UMD",
    "Omaha": "Omaha",
    "North Dakota": "UND",
    "St. Cloud State": "SCSU",
    "St. Thomas": "UST",
    "Western Michigan": "WMU",

    # Independents (5 teams)
    "Alaska": "Alaska",
    "Alaska-Anchorage": "UAA",
    "Lindenwood": "Linden",
    "Long Island": "LIU",
    "Stonehill": "Stonehil",

    # Alternate names used by College Hockey News
    "Michigan St.": "Mich St",
    "Ohio St.": "Ohio St",
    "Penn St.": "Penn St",
    "Bemidji St.": "Bemidji",
    "Ferris St.": "Ferris",
    "Lake Superior State": "LSSU",
    "Lk. Superior St.": "LSSU",
    "Minnesota St.": "Minn St",
    "Northern Mich.": "NMU",
    "Boston Univ.": "BU",
    "Boston U.": "BU",
    "UMass Lowell": "UML",
    "UNH": "UNH",
    "Arizona St.": "ASU",
    "Colorado Col.": "CC",
    "Minn.-Duluth": "UMD",
    "Minn. Duluth": "UMD",
    "Minnesota Duluth": "UMD",
    "St. Cloud St.": "SCSU",
    "Western Mich.": "WMU",
    "Miami (OH)": "Miami",
    "Alaska Fairbanks": "Alaska",
    "Army West Point": "Army",
    "Rensselaer": "RPI",
    "LIU": "LIU",
    "UConn": "UConn"
}


def normalizeTeam(team):
    return re.sub(r"[^a-z0-9]", "", str(team).lower())


NORMALIZED_TEAMS = {
    normalizeTeam(name): abbreviation
    for name, abbreviation in TEAM_ABBREVIATIONS.items()
}


def abbreviateTeam(team):
    team = str(team).strip()

    return NORMALIZED_TEAMS.get(
        normalizeTeam(team),
        team[:8]
    )