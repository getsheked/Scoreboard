import configparser


config = configparser.ConfigParser()

def pullData():
    config.read('config.ini')
    NHL=config.get('NHL',"NONE")
    return NHL

print(pullData())
