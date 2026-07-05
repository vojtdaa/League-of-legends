import streamlit as st

from api_calls import ddragon_patch, champion_data

def AllPlayers(players, a, region):
    name = players[a]['riotIdGameName']
    champ = players[a]['championName']
    kills = players[a]['kills']
    deaths = players[a]['deaths']
    assists = players[a]['assists']

    champ_key = next((v["id"] for v in champion_data.values() if v["id"].lower() == champ.lower()), champ)

    url_ikonky = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/img/champion/{champ_key}.png"
    st.markdown(
        f'<a class="player-link" href="?puuid={players[a]["puuid"]}&region={region}" style="color: white; text-decoration: none;">'
        f'<img src="{url_ikonky}" style="width:42px; height:42px; border-radius:4px;"> {name} - <b>{kills}/{deaths}/{assists}</b>'
        f'</a>',
        unsafe_allow_html=True
    )
    return

def CountKDA(kills, deaths, assists):
    if deaths == 0:
        return kills + assists
    else:
        return (kills + assists)/deaths
