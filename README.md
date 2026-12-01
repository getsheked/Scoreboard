# LED Scoreboard 

## The Basics
The idea is to build a tool that scrapes/collects sports data and presents in on a led matrix driven by a raspberry pi. What leagues and how the data is actually displayed is quite a personal thing, so what I like probably won't work for you, but it could easily be modified for your use, as such it is under a MIT license. The method i thought up is to scrape the data, format it into a dataframe or csv, and then pull data from that to present it 

## Leagues Supported
  - NCAA D1 Mens
  - NHL
## Set up

  ### On Boot Steps
  If you want it to run on boot, you will need to make a systemd file. Mine is in the files
### Dependencies
- [ ] - Pandas
- [ ] - BeautifulSoup
- [ ] - Requests
- [ ] - ConfigParser
- [ ] - Dev Tools
- [ ] - rpi-rgb-led-matrix

> This one is kind of a pain, you should follow the Adafruit guide found here: https://learn.adafruit.com/adafruit-rgb-matrix-plus-real-time-clock-hat-for-raspberry-pi/install-manually It might work to install the via the instructions on Hzeller's github, but it did not work for my pi02

## Credits/Shoutouts
- r/CollegeHockey Discord and RedSoxFan2194
- Zmalski for the NHL API documentation 
- CollegeHockeyNews.com
- Hzeller
- Adafruit
