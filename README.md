# Iran News Telegram Bot

Telegram bot that monitors international news sources about Iran, translates to Farsi, and posts to your channel.

## Features

- Monitors RSS feeds from Reuters, BBC, Al Jazeera, AP, Iran International, VOA
- Auto-translates English articles to Farsi
- Posts videos of military action and missile strikes
- `/newspaper` command - generates interactive HTML newspaper with today's news
- Only posts news from last 24 hours
- Deduplicates articles

## Deploy to Railway

1. Fork this repository
2. Go to [Railway](https://railway.app)
3. Create new project from GitHub repo
4. Add environment variables:
   - `BOT_TOKEN` - your Telegram bot token
   - `CHANNEL_ID` - your channel username (e.g., `@yourchannel`)
   - `CHECK_INTERVAL` - seconds between checks (default: 300)
   - `NEWS_MAX_AGE_HOURS` - max article age in hours (default: 24)
5. Deploy

## Run Locally

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your tokens
python bot.py
```

## Commands

- `/newspaper` - Get interactive newspaper with today's news
