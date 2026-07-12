import streamlit as st

def show_rank(GAME_NAME, TAG_LINE, tier, ranked_winrate, rank, leaguePoints, profile_pic_url):
    
    winrate_html = f'<p style="color: #aaa; margin: 0;">{round(ranked_winrate, 2)}%</p>' if ranked_winrate else ""
    
    if tier == "unranked":
        rank_icon_html = ""
    else:
        rank_icon_html = f'<img src="https://static.bigbrain.gg/assets/lol/ranks/s13/{tier}.png" style="width: 90px; height: 90px;">'

    st.markdown(
        f'<div style="display: flex;"><div style="background-color: #1a1a2e; padding: 10px; border-radius: 10px; display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">{rank_icon_html}<div><p style="color: #aaa; margin: 0; font-size: 14px;">{GAME_NAME}#{TAG_LINE}</p><h3 style="color: white; margin: 0;">{tier.capitalize()} {rank}</h3><p style="color: #aaa; margin: 0;">{leaguePoints} LP</p></div><div><img src="{profile_pic_url}" style="width: 40px; height: 40px;">{winrate_html}</div></div></div>',
        unsafe_allow_html=True
    )
    return

def show_most_played(most_games_played_with, most_played_profile_icon, region, hrac_puuid):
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
                    <p style="color: #aaa; margin: 0; font-size: 14px;">Most played with</p>
                    <a href="?puuid={hrac_puuid}&region={region}" style="color: white; text-decoration: none;" onmouseover="this.style.textDecoration='underline'" onmouseout="this.style.textDecoration='none'">
                        <h4 style="margin: 0;">{most_games_played_with}</h4>
                    </a>
                    <p style="color: #aaa; margin: 0; font-size: 14px;">{st.session_state.all_teammates[most_games_played_with]} games</p>
                </div>
                <img src="{most_played_profile_icon}" style="width: 40px; height: 40px;">
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    return

def show_gameinfo(zapas):

    url_tlacitka = f"?kliknuto={zapas['championName']}"

    st.markdown(
        f"""
        <div style="
            background-color: {zapas['barva_prouzku']}; 
            padding: 8px 12px; 
            border-radius: 6px; 
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 15px;
        ">
            <a href="{url_tlacitka}" target="_self" style="text-decoration: none; display: flex;">
                <img src="{zapas['url_ikonky']}" style="width: 60px; height: 60px; border-radius: 8px; border: 2px solid #888; cursor: pointer;" title="Klikni pro detail šampióna">
            </a>
            <h4 style="color: white; margin: 0; font-weight: bold;">
                {zapas['championName']} — {zapas['text_vysledku']} — {zapas['kills']}/{zapas['deaths']}/{zapas['assists']} — KDA {zapas['kda']}
            </h4>
        </div>
        """,
        unsafe_allow_html=True
    )
    return

def show_champion_image(url):
    st.image(url)