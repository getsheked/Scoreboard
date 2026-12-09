import re

TEAM_ABBREVIATIONS = {

    "Air Force": "AirForce",
    "Army": "Army",
    "Bentley": "Bentley",
    "Canisius": "Canisius",
    "Holy Cross": "HolyCrss",
    "Niagara": "Niagara",
    "RIT": "RIT",
    "Robert Morris": "RMU",
    "Sacred Heart": "SHU",

    "Michigan": "Michigan",
    "Michigan State": "Mich St",
    "Minnesota": "Minn",
    "Notre Dame": "ND",
    "Ohio State": "Ohio St",
    "Penn State": "Penn St",
    "Wisconsin": "Wisc",

    "Augustana": "Augie",
    "Bemidji State": "Bemidji",
    "Bowling Green": "BGSU",
    "Ferris State": "Ferris",
    "Lake Superior": "LSSU",
    "Michigan Tech": "MichTech",
    "Minnesota State": "Minn St",
    "Northern Michigan": "NMU",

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

    "Alaska": "Alaska",
    "Alaska-Anchorage": "UAA",
    "Lindenwood": "Linden",
    "Long Island": "LIU",
    "Stonehill": "Stonehil",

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
