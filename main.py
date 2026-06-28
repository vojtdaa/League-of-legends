import requests
import json
from dotenv import load_dotenv
import os
import streamlit as st

st.title("ranked.gg")

with open("databaze.json", "r") as f:
    databaze = json.load(f)


load_dotenv()
API_KEY = os.getenv("API_KEY")

HEADERS = {"X-Riot-Token": API_KEY}

GAME_NAME = st.text_input("Summoner name: ", value="LilYasuoVert", autocomplete="off")
TAG_LINE = st.text_input("Tag: ", value="eune", autocomplete="off")

region = st.selectbox("Server", ["EUNE", "EUW", "NA", "KR", "BR"])
server_map = {
    "EUNE": "eun1",
    "EUW": "euw1",
    "NA": "na1",
    "KR": "kr",
    "BR": "br1"
}

server = server_map[region]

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
def Api_Get(url):
    return requests.get(url, headers=HEADERS).json()

@st.cache_data
def get_latest_patch():
    return requests.get("https://ddragon.leagueoflegends.com/api/versions.json").json()[0]

@st.cache_data
def GetSummonerByPuuid(puuid, server):
    url = f"https://{server}.api.riotgames.com/lol/summoner/v4/summoners/by-puuid/{puuid}"
    r = requests.get(url, headers=HEADERS)
    return r.status_code, r.json()


ddragon_patch = get_latest_patch()
#------------------------------------------------------
#------------------------------------------------------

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
    
    status, summoner = GetSummonerByPuuid(puuid, server)
    if status == 404:
        st.error("Wrong region")
        st.stop()

    profileIconId = summoner["profileIconId"]
    profile_pic_url = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/profileicon/{profileIconId}.png"

    url = f"https://{server}.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"
    data = Api_Get(url)

    tier, rank, leaguePoints = "unranked", "", 0
    wins, losses = None, None
    for info in data:
        if info["queueType"] == "RANKED_SOLO_5x5":
            tier = info["tier"]
            rank = info["rank"]
            wins = info["wins"]
            losses = info["losses"]
            leaguePoints = info["leaguePoints"]


    if wins or losses:
        ranked_winrate = wins/(wins+losses)*100
    else:
        ranked_winrate = None
        
    tier = tier.lower()
    if tier == "unranked":
        st.markdown(
        f"""
        <div style="display: flex;">
            <div style="
                background-color: #1a1a2e;
                padding: 10px 10px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                gap: 10px;
                margin-bottom: 20px;
            ">
                <div>
                    <p style="color: #aaa; margin: 0; font-size: 14px;">{GAME_NAME}#{TAG_LINE}</p>
                    <h3 style="color: white; margin: 0;">{tier.capitalize()} {rank}</h3>
                    <p style="color: #aaa; margin: 0;">{leaguePoints} LP</p>
                </div>
                <img src="{profile_pic_url}" style="width: 40px; height: 40px;">
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    else:
        url_ikonky = f"https://static.bigbrain.gg/assets/lol/ranks/s13/{tier}.png"

        st.markdown(
        f"""
        <div style="display: flex;">
            <div style="
                background-color: #1a1a2e;
                padding: 10px 10px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                gap: 10px;
                margin-bottom: 20px;
            ">
                <img src="{url_ikonky}" style="width: 90px; height: 90px;">
                <div>
                    <p style="color: #aaa; margin: 0; font-size: 14px;">{GAME_NAME}#{TAG_LINE}</p>
                    <h3 style="color: white; margin: 0;">{tier.capitalize()} {rank}</h3>
                    <p style="color: #aaa; margin: 0;">{leaguePoints} LP</p>
                </div>
                <div>
                    <img src="{profile_pic_url}" style="width: 40px; height: 40px;">
                    <p style="color: #aaa; margin: 0;">{round(ranked_winrate, 2)}%</p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


    url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?queue=420"

    matches = Api_Get(url)
    st.session_state.api_requests += 1

    if not matches:
        with st.container(border=True):
            st.markdown("**No games this season**")
        st.stop()

    if "pocet_vyher" not in st.session_state:
        st.session_state.pocet_vyher = 0

    with st.container(border=True):
        for i in range(pocet_her):

            # pokud jeste neni v databazi, tak ulozi
            if matches[i] not in databaze["matches"]:

                url = f"https://europe.api.riotgames.com/lol/match/v5/matches/{matches[i]}"
                        
                data = Api_Get(url)

                st.session_state.api_requests += 1

                info = data["info"]

                databaze["matches"][matches[i]] = {
                    "gameCreation": info["gameCreation"],

                    "participants": {}
                }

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
                    
                    databaze["matches"][matches[i]]["participants"][player["puuid"]] = {
                        "riotIdGameName": player["riotIdGameName"],
                        "championName": player["championName"],
                        "kills": player["kills"],
                        "deaths": player["deaths"],
                        "assists": player["assists"],
                        "win": player["win"]                   
                    }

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

            url_ikonky = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{championName}.png"
                        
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

            players = list(databaze["matches"][matches[i]]["participants"].values())

            with st.expander("All players"):
                col1, col2 = st.columns([1, 1])

                with col1:
                    for a in range(5):
                        name = players[a]['riotIdGameName']
                        champ = players[a]['championName']
                        kills = players[a]['kills']
                        deaths = players[a]['deaths']
                        assists = players[a]['assists']

                        icon_url = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{champ}.png"

                        st.markdown(
                            f'<img src="{icon_url}" style="width:42px; height:42px; border-radius:4px;"> {name} - <b>{kills}/{deaths}/{assists}</b>',
                                unsafe_allow_html=True
                        )

                with col2:
                    for a in range(5, 10):
                        name = players[a]['riotIdGameName']
                        champ = players[a]['championName']
                        kills = players[a]['kills']
                        deaths = players[a]['deaths']
                        assists = players[a]['assists']

                        icon_url = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{champ}.png"

                        st.markdown(
                            f'<img src="{icon_url}" style="width:42px; height:42px; border-radius:4px;"> {name} - <b>{kills}/{deaths}/{assists}</b>',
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