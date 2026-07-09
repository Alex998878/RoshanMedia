import feedparser
import re
import base64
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
        if m.startswith('http') and 'logo' not in m.lower() and 'icon' not in m.lower() and 'avatar' not in m.lower():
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


async def download_image_as_base64(url: str) -> str:
    try:
        if not url or not url.startswith('http'):
            return ""
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    return ""
                content_type = resp.headers.get('Content-Type', 'image/jpeg')
                data = await resp.read()
                if len(data) < 1000:
                    return ""
                b64 = base64.b64encode(data).decode('utf-8')
                return f"data:{content_type};base64,{b64}"
    except Exception as e:
        logger.debug(f"Download failed for {url}: {e}")
        return ""


async def scrape_article_page(url: str) -> dict:
    result = {"content": "", "images": [], "video": ""}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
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
                    else:
                        body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.DOTALL)
                        if body_match:
                            body_html = body_match.group(1)
                            text_blocks = re.findall(r'<p[^>]*>(.*?)</p>', body_html, re.DOTALL)
                            if text_blocks:
                                result["content"] = ' '.join([clean_html(b) for b in text_blocks])
                            result["images"].extend(extract_all_images(body_html))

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
                        "all_images_b64": [],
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
                        "all_images_b64": [],
                    })
        except Exception as e:
            logger.error(f"Error fetching videos from {source}: {e}")
    return videos


async def enrich_articles(articles: list[dict]) -> list[dict]:
    enriched = []
    for article in articles:
        try:
            page_data = await scrape_article_page(article["link"])

            if page_data["content"] and len(page_data["content"]) > len(article.get("full_content", "")):
                article["full_content"] = page_data["content"]

            all_imgs = article.get("all_images", [])
            if page_data["images"]:
                all_imgs = list(dict.fromkeys(page_data["images"] + all_imgs))[:10]
            article["all_images"] = all_imgs

            if page_data["video"] and not article.get("video"):
                article["video"] = page_data["video"]

            if not article.get("image") and all_imgs:
                article["image"] = all_imgs[0]

            b64_images = []
            for img_url in all_imgs[:8]:
                b64 = await download_image_as_base64(img_url)
                if b64:
                    b64_images.append(b64)
            article["all_images_b64"] = b64_images

            if article.get("image") and not any(b64 for b64 in b64_images):
                main_b64 = await download_image_as_base64(article["image"])
                if main_b64:
                    article["all_images_b64"] = [main_b64]
                    article["image_b64"] = main_b64
            elif b64_images:
                article["image_b64"] = b64_images[0]
            else:
                article["image_b64"] = ""

        except Exception as e:
            logger.debug(f"Enrich failed: {e}")
            article["all_images_b64"] = []
            article["image_b64"] = ""
        enriched.append(article)
    return enriched


def fetch_today_news() -> list[dict]:
    start, now = get_today_iran()
    hours = (now - start).total_seconds() / 3600
    return fetch_news(max_hours=hours) + fetch_videos(max_hours=hours)
