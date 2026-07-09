import feedparser
import re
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


def clean_html(text: str) -> str:
    clean = re.sub(r'<[^>]+>', '', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def extract_image(entry) -> str:
    media = entry.get("media_content", [])
    if media:
        for m in media:
            if m.get("medium") == "image" or "image" in m.get("type", ""):
                return m.get("url", "")
    thumbnail = entry.get("media_thumbnail", [])
    if thumbnail:
        return thumbnail[0].get("url", "")
    enclosures = entry.get("enclosures", [])
    for e in enclosures:
        if "image" in e.get("type", ""):
            return e.get("href", e.get("url", ""))
    summary = entry.get("summary", "")
    img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', summary)
    if img_match:
        return img_match.group(1)
    return ""


def extract_video(entry) -> str:
    media = entry.get("media_content", [])
    for m in media:
        if m.get("medium") == "video" or "video" in m.get("type", ""):
            return m.get("url", "")
    links = entry.get("links", [])
    for l in links:
        if "video" in l.get("type", ""):
            return l.get("href", "")
    return ""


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
                author = entry.get("author", source)
                if not title or not link:
                    continue
                if max_hours is not None:
                    if not is_recent(published, max_hours):
                        continue
                if is_iran_related(title, summary):
                    full_content = clean_html(summary)[:2000]
                    articles.append({
                        "source": source,
                        "title": title,
                        "summary": clean_html(summary)[:800],
                        "full_content": full_content,
                        "link": link,
                        "category": get_category(title, summary),
                        "published": published,
                        "author": author,
                        "type": "text",
                        "image": extract_image(entry),
                        "video": extract_video(entry),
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
                author = entry.get("author", source)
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
                        "summary": clean_html(summary)[:500],
                        "full_content": clean_html(summary)[:2000],
                        "link": link,
                        "category": "جنگ",
                        "published": published,
                        "author": author,
                        "thumbnail": thumbnail or extract_image(entry),
                        "type": "video",
                        "video": extract_video(entry) or link,
                    })
        except Exception as e:
            logger.error(f"Error fetching videos from {source}: {e}")
    return videos


def fetch_today_news() -> list[dict]:
    start, now = get_today_iran()
    hours = (now - start).total_seconds() / 3600
    return fetch_news(max_hours=hours) + fetch_videos(max_hours=hours)
