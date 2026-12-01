import configparser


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

print(pullDataSettings(),displaySettings())
