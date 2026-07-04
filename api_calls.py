import requests
from dotenv import load_dotenv
import os
import streamlit as st

load_dotenv()

API_KEY = os.getenv("API_KEY")
HEADERS = {"X-Riot-Token": API_KEY}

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

@st.cache_data
def Api_Get(url):
    return requests.get(url, headers=HEADERS).json()

@st.cache_data
def get_latest_patch():
    return requests.get("https://ddragon.leagueoflegends.com/api/versions.json").json()[0]

ddragon_patch = get_latest_patch()

@st.cache_data
def GetSummonerByPuuid(puuid, server):
    url = f"https://{server}.api.riotgames.com/lol/summoner/v4/summoners/by-puuid/{puuid}"
    r = requests.get(url, headers=HEADERS)
    return r.status_code, r.json()

@st.cache_data
def get_champion_list():
    url = f"https://ddragon.leagueoflegends.com/cdn/{ddragon_patch}/data/en_US/champion.json"
    r = requests.get(url)
    return r.json()["data"]


champion_data = get_champion_list()
