# League of Legends Player Analytics (Python + Streamlit)

A web-based League of Legends stats tracker inspired by **u.gg**, built in **Python** with **Streamlit**, the **Riot Games REST API**, and **Data Dragon CDN**.

## Key Features

- **Player Profile & Ranked Stats:** Look up any player by Riot ID (`Name#Tag`) across multiple regions (`EUNE`, `EUW`, `NA`, `KR`, `BR`) with Solo/Duo tier, LP, profile icon, and ranked winrate.
- **Match History & KDA Breakdown:** Displays recent ranked matches with champion icons, win/loss indicators, KDA calculation, and expandable 10-player scoreboards with clickable teammate profiles.
- **Teammate Analytics:** Automatically detects the teammate you played the most games with in recent matches.
- **Local JSON Match Caching:** Stores fetched match data locally (`databaze.json`) and uses Streamlit `@st.cache_data` to minimize API calls and stay within Riot rate limits.
- **Modular Structure:** Separated into `main.py` (app flow & routing), `api_calls.py` (Riot API & Data Dragon client), `ui.py` (HTML/CSS Streamlit components), and `logic.py` (stats & KDA helpers).

## Project Structure

```text
.
├── main.py             # Main Streamlit app, routing & match caching
├── api_calls.py        # Riot Games API & Data Dragon requests
├── ui.py               # Custom Streamlit UI cards
├── logic.py            # KDA & scoreboard helper functions
├── reset_databaze.py   # Utility script to reset local match cache
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
└── README.md
```

## Setup & Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Add your Riot Games API key:**
   Get a free development API key from [developer.riotgames.com](https://developer.riotgames.com/) and create a `.env` file in the project root (see `.env.example`):
   ```env
   API_KEY=RGAPI-your-key-here
   ```
   *(Note: Riot personal development keys expire every 24 hours and need to be refreshed in `.env`.)*

3. **Run the app:**
   ```bash
   streamlit run main.py
   ```
