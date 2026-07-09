import feedparser
import re
import logging
import aiohttp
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
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def extract_all_images(text: str) -> list[str]:
    images = []
    matches = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', text)
    for m in matches:
        if m.startswith('//'):
            m = 'https:' + m
        if m.startswith('http'):
            images.append(m)
    return images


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
    images = extract_all_images(summary)
    if images:
        return images[0]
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


async def scrape_article_page(url: str) -> dict:
    result = {"content": "", "images": [], "video": ""}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    return result
                html = await resp.text()

                og_image = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', html)
                if og_image:
                    result["images"].append(og_image.group(1))

                og_video = re.search(r'<meta[^>]+property=["\']og:video["\'][^>]+content=["\']([^"\']+)["\']', html)
                if og_video:
                    result["video"] = og_video.group(1)

                twitter_image = re.search(r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)["\']', html)
                if twitter_image and twitter_image.group(1) not in result["images"]:
                    result["images"].append(twitter_image.group(1))

                article_match = re.search(r'<article[^>]*>(.*?)</article>', html, re.DOTALL)
                if article_match:
                    article_html = article_match.group(1)
                    result["content"] = clean_html(article_html)
                    result["images"].extend(extract_all_images(article_html))
                else:
                    main_match = re.search(r'<main[^>]*>(.*?)</main>', html, re.DOTALL)
                    if main_match:
                        result["content"] = clean_html(main_match.group(1))
                        result["images"].extend(extract_all_images(main_match.group(1)))

                seen = set()
                unique_images = []
                for img in result["images"]:
                    if img not in seen:
                        seen.add(img)
                        unique_images.append(img)
                result["images"] = unique_images[:10]

    except Exception as e:
        logger.debug(f"Scrape failed for {url}: {e}")
    return result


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
                    feed_images = extract_all_images(summary)
                    article_image = extract_image(entry)
                    all_images = feed_images if feed_images else ([article_image] if article_image else [])
                    articles.append({
                        "source": source,
                        "title": title,
                        "summary": clean_html(summary)[:800],
                        "full_content": clean_html(summary),
                        "link": link,
                        "category": get_category(title, summary),
                        "published": published,
                        "author": author,
                        "type": "text",
                        "image": article_image,
                        "all_images": all_images,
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
                        "full_content": clean_html(summary),
                        "link": link,
                        "category": "جنگ",
                        "published": published,
                        "author": author,
                        "thumbnail": thumbnail or extract_image(entry),
                        "type": "video",
                        "video": extract_video(entry) or link,
                        "all_images": [thumbnail] if thumbnail else [],
                    })
        except Exception as e:
            logger.error(f"Error fetching videos from {source}: {e}")
    return videos


async def enrich_articles(articles: list[dict]) -> list[dict]:
    enriched = []
    for article in articles:
        if article.get("full_content") and len(article["full_content"]) > 200:
            enriched.append(article)
            continue
        try:
            page_data = await scrape_article_page(article["link"])
            if page_data["content"] and len(page_data["content"]) > len(article.get("full_content", "")):
                article["full_content"] = page_data["content"]
            if page_data["images"]:
                existing = article.get("all_images", [])
                article["all_images"] = list(dict.fromkeys(page_data["images"] + existing))[:10]
                if not article.get("image") and page_data["images"]:
                    article["image"] = page_data["images"][0]
            if page_data["video"] and not article.get("video"):
                article["video"] = page_data["video"]
        except Exception as e:
            logger.debug(f"Enrich failed: {e}")
        enriched.append(article)
    return enriched


def fetch_today_news() -> list[dict]:
    start, now = get_today_iran()
    hours = (now - start).total_seconds() / 3600
    return fetch_news(max_hours=hours) + fetch_videos(max_hours=hours)
