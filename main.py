import json
import os
import streamlit as st

from api_calls import FindPlayer, Api_Get, GetSummonerByPuuid, ddragon_patch, champion_data
from ui import show_rank, show_most_played, show_gameinfo, show_champion_image
from logic import AllPlayers, CountKDA

st.title("LoL Player Analytics")

if os.path.exists("databaze.json"):
    with open("databaze.json", "r") as f:
        databaze = json.load(f)
else:
    databaze = {"matches": {}}

params = st.query_params

if "kliknuto" in params:
    auto_load = False
    champ_name = params["kliknuto"]
    
    # Tlačítko pro návrat zpět do trackeru
    if st.button("⬅ Zpět na historii zápasů"):
        st.query_params.clear()  # Smaže "?kliknuto=..." z URL
        st.rerun()               # Přenačte čistou hlavní stránku

    
        
    st.title(f"Detail šampióna: {champ_name}")
    st.write(f"{champ_name} je velice silná postava.")
    show_champion_image(f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{champ_name}.png")
    # ... zbytek tvého kódu pro detail šampióna ...

else:
    default_nick = params.get("nick", "LilYasuoVert#eune")

    if "puuid" in params:
        data = Api_Get(f"https://europe.api.riotgames.com/riot/account/v1/accounts/by-puuid/{params['puuid']}")
        default_nick = f"{data['gameName']}#{data['tagLine']}"
        auto_load = True
    else:
        default_nick = "LilYasuoVert#eune"
        auto_load = False


    default_region = params.get("region", "EUNE")

    NICK = st.text_input("Summoner name and tag:", value=default_nick, autocomplete="off")
    region = st.selectbox("Server", ["EUNE", "EUW", "NA", "KR", "BR"], index=["EUNE", "EUW", "NA", "KR", "BR"].index(default_region))

    Load_but = st.button("Load")

    if  NICK.count("#") != 1:
        st.error("Zadej nick#tag")
        st.stop()

    GAME_NAME, TAG_LINE = NICK.split("#")

    if " " in NICK:
        GAME_NAME = GAME_NAME.strip()
        TAG_LINE = TAG_LINE.strip()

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

    champ_id_map = {v["key"]: v["id"] for v in champion_data.values()} 

    if GAME_NAME and TAG_LINE:
        auto_load = True

    #------------------------------------------------------
    #------------------------------------------------------
    if Load_but or auto_load:
        with st.spinner("Loading profile..."):

            # pokud neni vyplnene jmeno nebo tag tak vyhodi error
            if not GAME_NAME or not TAG_LINE:
                st.error("Fill the Summener name and Tag!")
                st.stop()

            st.session_state.all_teammates = {}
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
            url = f"https://europe.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?queue=420"

            matches = Api_Get(url)
            st.session_state.api_requests += 1

            if not matches:
                # Smazáno st.write(...) které způsobovalo zmatení Streamlitu
                show_rank(GAME_NAME, TAG_LINE, tier, ranked_winrate, rank, leaguePoints, profile_pic_url)
                with st.container(border=True):
                    st.markdown("**No games this season**")
                st.stop()

            if "pocet_vyher" not in st.session_state:
                st.session_state.pocet_vyher = 0

            prouzky = []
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
                #------------------------------------------------------------------------------------

                # vytvori barvu prouzku
                if win:
                    barva_prouzku = "#28a745"
                    text_vysledku = "Win"
                else:
                    barva_prouzku = "#dc3545"
                    text_vysledku = "Loss"

                champ_key = next((v["id"] for v in champion_data.values() if v["id"].lower() == championName.lower()), championName)
                url_ikonky = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{champ_key}.png"
                
                prouzky.append({
                    "win": win,
                    "barva_prouzku": barva_prouzku,
                    "url_ikonky": url_ikonky,
                    "championName": championName,
                    "text_vysledku": text_vysledku,
                    "kills": kills,
                    "deaths": deaths,
                    "assists": assists,
                    "kda": kda,
                    "players": [{"puuid": puuid, **data} for puuid, data in databaze["matches"][matches[i]]["participants"].items()]
                    })
                
                for player in prouzky[i]["players"]:
                    name = player["riotIdGameName"]
                    if name == GAME_NAME:
                        continue
                    if player["win"] == win:
                        st.session_state.all_teammates[name] = st.session_state.all_teammates.get(name, 0) + 1

            most_games_played_with = max(st.session_state.all_teammates, key=st.session_state.all_teammates.get) if st.session_state.all_teammates else None        
                        
            hrac_puuid = None
            if most_games_played_with:
                for zapas in prouzky:
                    for player in zapas["players"]:
                        if player["riotIdGameName"] == most_games_played_with:
                            hrac_puuid = player["puuid"]
                            break
                    if hrac_puuid:
                        break
            
            spolecne_hry = 0
            spolecne_vyhry = 0

            for zapas in prouzky:
                for player in zapas["players"]:
                    if player["riotIdGameName"] == most_games_played_with and player["win"] == zapas["win"]:
                        spolecne_hry += 1
                        if zapas["win"]:
                            spolecne_vyhry += 1

            spolecny_winrate = round(spolecne_vyhry / spolecne_hry * 100, 1) if spolecne_hry > 0 else 0

            status, summoner = GetSummonerByPuuid(hrac_puuid, server)
            profileIconId = summoner["profileIconId"]

            most_played_profile_icon = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/profileicon/{profileIconId}.png"

        #----------------------------------------------------------------------------------------------------------
        #----------------------------------------------------------------------------------------------------------    
        #----------------------------------------------------------------------------------------------------------
        col1_rank, col2_most_played = st.columns([1, 1])

        with col1_rank:
            show_rank(GAME_NAME, TAG_LINE, tier, ranked_winrate, rank, leaguePoints, profile_pic_url)

        with col2_most_played:
            show_most_played(most_games_played_with, most_played_profile_icon, region, hrac_puuid)

        with st.container(border=True):
            for zapas in prouzky:
                show_gameinfo(zapas)

                with st.expander("All players"):
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        for a in range(5):
                            AllPlayers(zapas["players"], a, region)
                    with col2:
                        for a in range(5, 10):
                            AllPlayers(zapas["players"], a, region)
        
        # vypocita a vypise WR (barevne)
        dnesni_winrate = round(st.session_state.pocet_vyher/pocet_her*100, 1)
        with st.expander("Additional info"):
            st.write(f"Most games played with: {most_games_played_with}")
            st.write(f"Win count: {st.session_state.pocet_vyher}")
            st.write(f"Winrate of this session: :green[{dnesni_winrate}%]" if dnesni_winrate > 50 else f"Winrate techto zapasu: :red[{dnesni_winrate}%]")
            st.write(f"API loaded: {st.session_state.api_requests}")
            st.write(f"Loaded from database: {st.session_state.nacteno_z_databaze} zapasu")
    
        with open("databaze.json", "w") as f:
            json.dump(databaze, f, indent = 2)
