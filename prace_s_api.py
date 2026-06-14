import requests

API_KEY = "RGAPI-5f148e6d-41cd-49c8-b321-117983abbf04"

HEADERS = {"X-Riot-Token": API_KEY}

GAME_NAME = str(input("Jmeno: "))
TAG_LINE = str(input("Tag: "))

'''GAME_NAME = "LilYasuoVert"
TAG_LINE = "eune"'''

pocet_her = int(input("Pocet dnesnich her: "))
if pocet_her > 20:
    pocet_her = 20

url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{GAME_NAME}/{TAG_LINE}"
puuid = requests.get(url, headers=HEADERS).json()["puuid"]

url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"
matches = requests.get(url, headers=HEADERS).json()

pocet_vyher = 0

for i in range(pocet_her):
    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{matches[i]}"
    data = requests.get(url, headers=HEADERS).json()

    info = data["info"]

    for player in info["participants"]:
        if player["puuid"] == puuid:
            # vypocita pocet her a vyher
            if player["win"]:
                pocet_vyher += 1

            # vypise napr.: 1. hra: Senna (6/9/12)
            print(f"{pocet_her-i}. hra: {player["championName"]} ({player["kills"]}/{player["deaths"]}/{player["assists"]})", end =" ")
            
            # vypocet KDA
            if player["deaths"] == 0:
                kda = player["kills"] + player["assists"]
            else:   
                kda = (player["kills"] + player["assists"]) / player["deaths"]
            kda = round(kda, 1)

            # barvy KDA
            if kda < 1:
                print(f"KDA: \033[31m{kda}\033[0m", end =" ")
            elif kda < 3:
                print(f"KDA: {kda}", end=" ")
            elif kda < 6:
                print(f"KDA: \033[34m{kda}\033[0m", end=" ")
            else: 
                print(f"KDA: \033[33m{kda}\033[0m", end=" ")
        
            print("-- \033[32mWIN\033[0m" if player["win"] else "-- \033[31mLOSE\033[0m")

# vypocita a vypise WR (barevne)
dnesni_winrate = round(pocet_vyher/pocet_her*100, 1)
print()
print(f"Winrate teto session: \033[32m{dnesni_winrate}%\033[0m" if dnesni_winrate > 50 else f"Winrate teto session: \033[31m{dnesni_winrate}%\033[0m")
print()