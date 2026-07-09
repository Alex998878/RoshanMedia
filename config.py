import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "300"))

NEWS_MAX_AGE_HOURS = int(os.getenv("NEWS_MAX_AGE_HOURS", "24"))

RSS_FEEDS = {
    "Reuters": "https://feeds.reuters.com/Reuters/worldNews",
    "BBC": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "AP News": "https://rsshub.app/apnews/topics/world-news",
    "Iran International": "https://www.iranintl.com/en/rss",
    "VOA": "https://www.voanews.com/api/z_qoereqnp",
    "Netblocks": "https://netblocks.org/reports/rss",
}

VIDEO_FEEDS = {
    "Iran Military": "https://www.youtube.com/feeds/videos.xml?channel_id=UCwGjiZAl3w9dW0PQJxds-gw",
    "Combat Footage": "https://www.youtube.com/feeds/videos.xml?channel_id=UCwGjiZAl3w9dW0PQJxds-gw",
    "Iran News": "https://www.youtube.com/feeds/videos.xml?channel_id=UCwGjiZAl3w9dW0PQJxds-gw",
}

IRAN_KEYWORDS = [
    "iran", "iranian", "tehran", "persia", "persian",
    "khamenei", "raisi", "pezeshkian", "irgc", "sepah",
    "nuclear", "sanction", "strait of hormuz", "persian gulf",
    "mahsa", "protest", "internet shutdown", "netblocks",
    "ayatollah", "mullah", "regime",
]

VIDEO_KEYWORDS = [
    "missile", "strike", "attack", "drone", "military",
    "bombing", "airstrike", "explosion", "combat", "war",
    "irgc", "sepah", "launch", "rocket", "defense",
]

CATEGORY_KEYWORDS = {
    "جنگ": ["war", "military", "attack", "strike", "missile", "drone", "conflict"],
    "سیاست": ["politics", "political", "election", "vote", "president", "diplomacy"],
    "اقتصاد": ["economy", "economic", "oil", "sanction", "trade", "currency", "rial"],
    "اینترنت": ["internet", "netblocks", "shutdown", "censorship", "cyber", "vpn"],
    "اجتماعی": ["protest", "human rights", "women", "activist", "arrest", "prison"],
}
