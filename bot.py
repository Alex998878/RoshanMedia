import asyncio
import re
import json
import os
import logging
import aiohttp
from telegram import Bot, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN, CHANNEL_ID, CHECK_INTERVAL
from feeds import fetch_news, fetch_videos, fetch_today_news, enrich_articles
from translator import translate_to_farsi
from formatter import format_message
from newspaper import generate_newspaper

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

posted_links = set()
LINKS_FILE = os.path.join(os.path.dirname(__file__), "posted_links.json")


def save_links():
    try:
        with open(LINKS_FILE, "w") as f:
            json.dump(list(posted_links), f)
    except Exception as e:
        logger.error(f"Failed to save links: {e}")


def load_links_from_file():
    try:
        if os.path.exists(LINKS_FILE):
            with open(LINKS_FILE, "r") as f:
                links = json.load(f)
                posted_links.update(links)
            logger.info(f"Loaded {len(links)} links from file")
    except Exception as e:
        logger.warning(f"Could not load links file: {e}")


async def load_channel_history(bot: Bot):
    global posted_links

    load_links_from_file()

    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                data = await resp.json()
                if data.get("ok"):
                    for update in data.get("result", []):
                        msg = update.get("channel_post") or update.get("message")
                        if msg and str(msg.get("chat", {}).get("id")) == str(CHANNEL_ID):
                            text = msg.get("text", "")
                            links = re.findall(r'https?://[^\s<>"]+', text)
                            for link in links:
                                posted_links.add(link.rstrip('...'))
    except Exception as e:
        logger.warning(f"Could not load history via getUpdates: {e}")

    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChat"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params={"chat_id": CHANNEL_ID}) as resp:
                data = await resp.json()
                if data.get("ok"):
                    logger.info(f"Channel accessible: {data['result'].get('title', 'unknown')}")
    except Exception as e:
        logger.warning(f"Channel check failed: {e}")

    save_links()
    logger.info(f"Total unique links loaded: {len(posted_links)}")


def is_already_posted(link: str) -> bool:
    clean_link = link.rstrip('...')
    return clean_link in posted_links


async def post_article(bot: Bot, article: dict):
    global posted_links
    try:
        article["title_fa"] = translate_to_farsi(article["title"])
        article["summary_fa"] = translate_to_farsi(article.get("summary", ""))
        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=format_message(article, CHANNEL_ID),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False,
        )
        posted_links.add(article["link"].rstrip('...'))
        save_links()
        logger.info(f"Posted: {article['title_fa'][:50]}")
    except Exception as e:
        logger.error(f"Failed: {e}")


async def fetch_today_news_async() -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, fetch_today_news)


async def cmd_newspaper(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📄 در حال تولید روزنامه امروز...")
    try:
        articles = await fetch_today_news_async()
        await update.message.reply_text(f"🔍 در حال دریافت محتوای کامل {len(articles)} خبر...")
        articles = await enrich_articles(articles)
        for item in articles:
            item["title_fa"] = translate_to_farsi(item["title"])
            item["summary_fa"] = translate_to_farsi(item.get("summary", ""))

        if not articles:
            await update.message.reply_text("📭 امروز خبر جدیدی یافت نشد.")
            return

        filepath = generate_newspaper(articles)
        with open(filepath, "rb") as f:
            await update.message.reply_document(
                document=f,
                filename="roshan-media-newspaper.html",
                caption=f"📰 روزنامه Roshan Media\n📊 {len(articles)} خبر از ساعت ۰۰:۰۰ تا الان",
            )
    except Exception as e:
        await update.message.reply_text(f"❌ خطا: {e}")


async def news_loop(bot: Bot):
    while True:
        try:
            from config import NEWS_MAX_AGE_HOURS
            articles = fetch_news(max_hours=NEWS_MAX_AGE_HOURS)
            videos = fetch_videos(max_hours=NEWS_MAX_AGE_HOURS)
            all_items = articles + videos
            new_items = [a for a in all_items if not is_already_posted(a["link"])]
            logger.info(f"Found {len(new_items)} new items ({len(articles)} news, {len(videos)} videos)")
            for item in new_items:
                await post_article(bot, item)
                await asyncio.sleep(2)
        except Exception as e:
            logger.error(f"Loop error: {e}")
        await asyncio.sleep(CHECK_INTERVAL)


async def post_init(app: Application):
    await load_channel_history(app.bot)
    app.add_handler(CommandHandler("newspaper", cmd_newspaper))
    asyncio.create_task(news_loop(app.bot))
    logger.info("Bot started with dual dedup (file + API)")


def main():
    if not BOT_TOKEN or not CHANNEL_ID:
        logger.error("Set BOT_TOKEN and CHANNEL_ID in .env")
        return

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.run_polling()


if __name__ == "__main__":
    main()
