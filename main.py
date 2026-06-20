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

GAME_NAME = st.text_input("Summoner name: ", value="LilYasuoVert", autocomplete="off")
TAG_LINE = st.text_input("Tag: ", value="eune", autocomplete="off")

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
    # pokud neni vyplnene jmeno nebo tag tak vyhodi error
    if not GAME_NAME or not TAG_LINE:
        st.error("Fill the Summener name and Tag!")
        st.stop()

    st.session_state.pocet_vyher = 0
    st.session_state.api_requests = 0
    st.session_state.nacteno_z_databaze = 0

    puuid = FindPlayer(GAME_NAME, TAG_LINE)
    st.session_state.api_requests += 1
    if not puuid:
        st.error("Player not found")
        st.stop()

    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"

    matches = GetMatches(url)
    st.session_state.api_requests += 1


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

        # vytvori barvu prouzku
        if win:
            barva_prouzku = "#28a745"
            text_vysledku = "Výhra"
        else:
            barva_prouzku = "#dc3545"
            text_vysledku = "Prohra"

        url_ikonky = f"https://ddragon.leagueoflegends.com/cdn/16.1.1/img/champion/{championName}.png"

        with st.container(border=True):
            
            #vytvori barevny prouzek v html
            st.markdown(
                f"""
                <div style="
                    background-color: {barva_prouzku}; 
                    padding: 8px 12px; 
                    border-radius: 6px; 
                    margin-bottom: 15px;
                    display: flex;
                    align-items: center;
                    gap: 15px;
                ">
                    <img src="{url_ikonky}" style="width: 60px; height: 60px; border-radius: 8px; border: 2px solid #888;">
                    <h4 style="color: white; margin: 0; font-weight: bold;">
                        {championName} — {text_vysledku} — {kills}/{deaths}/{assists} — KDA {kda}
                    </h4>
                </div>
                """, 
                unsafe_allow_html=True
            )


        # barvy KDA <1 <3 <6 >= 6

    # vypocita a vypise WR (barevne)
    dnesni_winrate = round(st.session_state.pocet_vyher/pocet_her*100, 1)

    st.write(f"Pocet vyher: {st.session_state.pocet_vyher}")
    st.write(f"Winrate techto zapasu: :green[{dnesni_winrate}%]" if dnesni_winrate > 50 else f"Winrate techto zapasu: :red[{dnesni_winrate}%]")
    st.write(f"API nacteno: {st.session_state.api_requests}")
    st.write(f"Z databaze nacteno: {st.session_state.nacteno_z_databaze} zapasu")
   


    with open("databaze.json", "w") as f:
        json.dump(databaze, f, indent = 2)