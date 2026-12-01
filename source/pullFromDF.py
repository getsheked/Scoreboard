import configparser


config = configparser.ConfigParser()

def pullData():
    config.read('config.ini')
    NHL=config.get('Teams','NHL',fallback="none")
    return NHL

print(pullData())
