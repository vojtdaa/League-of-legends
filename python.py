import requests

API_KEY = "RGAPI-743272c5-c417-41aa-9e56-7326433809ec"

HEADERS = {"X-Riot-Token": API_KEY}

GAME_NAME = "LilYasuoVert"
TAG_LINE = "eune"

url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{GAME_NAME}/{TAG_LINE}"
puuid = requests.get(url, headers=HEADERS).json()["puuid"]

url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"
matches = requests.get(url, headers=HEADERS).json()

url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{matches[0]}"
data = requests.get(url, headers=HEADERS).json()

info = data["info"]

for i in info:
    print(i)