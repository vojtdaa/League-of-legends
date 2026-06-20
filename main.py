import requests
import json
from dotenv import load_dotenv
import os
import streamlit as st

st.title("League tracker")

with open("databaze.json", "r") as f:
    databaze = json.load(f)


load_dotenv()

API_KEY = os.getenv("API_KEY")

HEADERS = {"X-Riot-Token": API_KEY}

GAME_NAME = st.text_input("Summoner name: ", autocomplete="off")
TAG_LINE = st.text_input("Tag: ", autocomplete="off")

if "nacteno_z_databaze" not in st.session_state:
    st.session_state.nacteno_z_databaze = 0

pocet_her = 10

if "api_requests" not in st.session_state:
    st.session_state.api_requests = 0


@st.cache_data
def FindPlayer(GAME_NAME, TAG_LINE):
    url = f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{GAME_NAME}/{TAG_LINE}"
    r = requests.get(url, headers=HEADERS)

    if r.status_code == 404:
        print("Player not found!")
        return

    # testuje platnost api klice a dalsi chyby
    if r.status_code != 200:
        st.error(f"API error: {r.status_code}")
        st.stop()

    return r.json()["puuid"]

def CountKDA(kills, deaths, assists):
    if deaths == 0:
        return kills + assists
    else:
        return (kills + assists)/deaths

@st.cache_data
def GetMatches(url):
    return requests.get(url, headers=HEADERS).json() 

@st.cache_data
def GetData(url):
    return requests.get(url, headers=HEADERS).json()

if st.button("Load"):
   
    st.session_state.pocet_vyher = 0
    st.session_state.api_requests = 0
    st.session_state.nacteno_z_databaze = 0

    puuid = FindPlayer(GAME_NAME, TAG_LINE)
    if not puuid:
        st.error("Player not found")
        st.stop()

    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"

    matches = GetMatches(url)


    if "pocet_vyher" not in st.session_state:
        st.session_state.pocet_vyher = 0

    for i in range(pocet_her):

        # pokud jeste neni v databazi, tak ulozi
        if matches[i] not in databaze["matches"] or puuid not in databaze["matches"][matches[i]]["participants"]:

            url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{matches[i]}"
                       
            data = GetData(url)

            st.session_state.api_requests += 1

            info = data["info"]

            for player in info["participants"]:

                # hleda zvoleneho hrace
                if player["puuid"] == puuid:

                    # vypocita pocet vyher
                    if player["win"]:
                        st.session_state.pocet_vyher += 1

                    championName = player["championName"]
                    kills = player["kills"]
                    deaths = player["deaths"]
                    assists = player["assists"]
                    win = player["win"]
                    gameCreation = info["gameCreation"]
                    
                    # vypocet KDA
                    kda = round(CountKDA(player["kills"], player["deaths"], player["assists"]), 1)

                    break
            
            # vytvori v databazi cely match
            if matches[i] not in databaze["matches"]:
                databaze["matches"][matches[i]] = {
                    "gameCreation": gameCreation,

                    "participants": {
                        puuid: {
                            "championName": championName,
                            "kills": kills,
                            "deaths": deaths,
                            "assists": assists,
                            "win": win}}
                }
            
            # pouze prida dalsiho hrace a jeho staty
            else:
                databaze["matches"][matches[i]]["participants"][puuid] = {
                            "championName": championName,
                            "kills": kills,
                            "deaths": deaths,
                            "assists": assists,
                            "win": win}


        else:
            st.session_state.nacteno_z_databaze += 1
            championName = databaze["matches"][matches[i]]["participants"][puuid]["championName"]
            kills = databaze["matches"][matches[i]]["participants"][puuid]["kills"]
            deaths = databaze["matches"][matches[i]]["participants"][puuid]["deaths"]
            assists = databaze["matches"][matches[i]]["participants"][puuid]["assists"]
            win = databaze["matches"][matches[i]]["participants"][puuid]["win"]

            # vypocita pocet vyher
            if win == True:
                st.session_state.pocet_vyher += 1

            # vypocet KDA
            kda = round(CountKDA(kills, deaths, assists), 1)


        #-----------------------------------------------------------------------
        # vypise napr.: 1. hra: Senna (6/9/12)
        print(f"{pocet_her-i}. hra: {championName} ({kills}/{deaths}/{assists})", end =" ")

        st.dataframe([{
            "champion": championName,
            "kills": kills,
            "deaths": deaths,
            "assists": assists,
            "kda": kda
        }])

        # barvy KDA
        if kda < 1:
            print(f"KDA: \033[31m{kda}\033[0m", end =" ")
        elif kda < 3:
            print(f"KDA: {kda}", end=" ")
        elif kda < 6:
            print(f"KDA: \033[34m{kda}\033[0m", end=" ")
        else: 
            print(f"KDA: \033[33m{kda}\033[0m", end=" ")

        print("-- \033[32mWIN\033[0m" if win else "-- \033[31mLOSE\033[0m")

    # vypocita a vypise WR (barevne)
    dnesni_winrate = round(st.session_state.pocet_vyher/pocet_her*100, 1)
    print()
    print(f"Winrate teto session: \033[32m{dnesni_winrate}%\033[0m" if dnesni_winrate > 50 else f"Winrate teto session: \033[31m{dnesni_winrate}%\033[0m")
    print(f"API requestů využito: {st.session_state.api_requests}")
    print(f"Z databaze nacteno: {st.session_state.nacteno_z_databaze} zapasu")

    with open("databaze.json", "w") as f:
        json.dump(databaze, f, indent = 2)

#st.write(f"API nacteno: {st.session_state.api_requests}")