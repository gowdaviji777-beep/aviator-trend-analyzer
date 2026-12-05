# Aviator Trend Analyzer V2

A mobile-friendly Streamlit dashboard plus an optional Telegram bot for manually recording multiplier results and viewing historical statistics.

## Important limitation
This tool describes recorded history. Aviator outcomes are random; historical streaks, averages, and charts cannot reliably predict the next multiplier or create a betting edge. It does not connect to the game, scrape results, or place bets.

## Run the dashboard
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run the Telegram bot
1. Create a bot using Telegram's official BotFather.
2. Set the token as an environment variable named `TELEGRAM_BOT_TOKEN`.
3. Run:
```bash
python bot.py
```

The bot accepts multiplier messages such as `1.45`, and supports `/stats` and `/last`.

## Hosting note
For a public dashboard, deploy `app.py` to Streamlit Community Cloud from GitHub. Streamlit Community Cloud's local filesystem is not guaranteed to be permanent storage; use a persistent database for long-term hosted history. The dashboard and Telegram bot must use the same persistent database if you want their entries synchronized.
