import feedparser
import logging
from datetime import datetime, timedelta, timezone
from config import IRAN_KEYWORDS, RSS_FEEDS, VIDEO_FEEDS, VIDEO_KEYWORDS, CATEGORY_KEYWORDS

logger = logging.getLogger(__name__)

IRAN_TZ = timezone(timedelta(hours=3, minutes=30))


def get_today_iran() -> tuple[datetime, datetime]:
    now = datetime.now(IRAN_TZ)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start, now


def is_recent(published_str: str, max_hours: int) -> bool:
    if not published_str:
        return True
    try:
        from email.utils import parsedate_to_datetime
        pub_date = parsedate_to_datetime(published_str)
        if pub_date.tzinfo is None:
            pub_date = pub_date.replace(tzinfo=timezone.utc)
        return pub_date > datetime.now(timezone.utc) - timedelta(hours=max_hours)
    except Exception:
        return True


def is_since_midnight_iran(published_str: str) -> bool:
    if not published_str:
        return True
    try:
        from email.utils import parsedate_to_datetime
        pub_date = parsedate_to_datetime(published_str)
        if pub_date.tzinfo is None:
            pub_date = pub_date.replace(tzinfo=timezone.utc)
        start, _ = get_today_iran()
        return pub_date >= start
    except Exception:
        return True


def is_iran_related(title: str, summary: str) -> bool:
    text = f"{title} {summary}".lower()
    return any(kw in text for kw in IRAN_KEYWORDS)


def is_war_video(title: str, summary: str) -> bool:
    text = f"{title} {summary}".lower()
    return any(kw in text for kw in VIDEO_KEYWORDS)


def get_category(title: str, summary: str) -> str:
    text = f"{title} {summary}".lower()
    cats = [cat for cat, kws in CATEGORY_KEYWORDS.items() if any(k in text for k in kws)]
    return " ".join(cats[:2]) if cats else "ایران"


def fetch_news(max_hours: int = None) -> list[dict]:
    articles = []
    for source, url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:15]:
                title = entry.get("title", "")
                summary = entry.get("summary", entry.get("description", ""))
                link = entry.get("link", "")
                published = entry.get("published", "")
                if not title or not link:
                    continue
                if max_hours is not None:
                    if not is_recent(published, max_hours):
                        continue
                if is_iran_related(title, summary):
                    articles.append({
                        "source": source,
                        "title": title,
                        "summary": summary[:500],
                        "link": link,
                        "category": get_category(title, summary),
                        "published": published,
                        "type": "text",
                    })
        except Exception as e:
            logger.error(f"Error fetching {source}: {e}")
    return articles


def fetch_videos(max_hours: int = None) -> list[dict]:
    videos = []
    for source, url in VIDEO_FEEDS.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                summary = entry.get("summary", entry.get("description", ""))
                link = entry.get("link", "")
                published = entry.get("published", "")
                media = entry.get("media_thumbnail", [{}])
                thumbnail = media[0].get("url", "") if media else ""
                if not title or not link:
                    continue
                if max_hours is not None:
                    if not is_recent(published, max_hours):
                        continue
                if is_war_video(title, summary):
                    videos.append({
                        "source": source,
                        "title": title,
                        "summary": summary[:300],
                        "link": link,
                        "category": "جنگ",
                        "published": published,
                        "thumbnail": thumbnail,
                        "type": "video",
                    })
        except Exception as e:
            logger.error(f"Error fetching videos from {source}: {e}")
    return videos


def fetch_today_news() -> list[dict]:
    start, now = get_today_iran()
    hours = (now - start).total_seconds() / 3600
    return fetch_news(max_hours=hours) + fetch_videos(max_hours=hours)
