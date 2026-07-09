import asyncio
import re
import logging
from telegram import Bot, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN, CHANNEL_ID, CHECK_INTERVAL
from feeds import fetch_news, fetch_videos, fetch_today_news
from translator import translate_to_farsi
from formatter import format_message
from newspaper import generate_newspaper

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

posted_links = set()


async def load_channel_history(bot: Bot):
    global posted_links
    try:
        history = await bot.get_history(chat_id=CHANNEL_ID, limit=500)
        for msg in history:
            if msg.text:
                links = re.findall(r'https?://[^\s<>"]+', msg.text)
                for link in links:
                    posted_links.add(link.rstrip('...'))
        logger.info(f"Loaded {len(posted_links)} links from channel history")
    except Exception as e:
        logger.warning(f"Could not load channel history: {e}")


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
        logger.info(f"Posted: {article['title_fa'][:50]}")
    except Exception as e:
        logger.error(f"Failed: {e}")


async def cmd_newspaper(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📄 در حال تولید روزنامه امروز...")
    try:
        articles = fetch_today_news()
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
                filename="iran-news-newspaper.html",
                caption=f"📰 روزنامه اخبار امروز ایران\n📊 {len(articles)} خبر از ساعت ۰۰:۰۰ تا الان",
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
    logger.info("Bot started with dedup via channel history")


def main():
    if not BOT_TOKEN or not CHANNEL_ID:
        logger.error("Set BOT_TOKEN and CHANNEL_ID in .env")
        return

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.run_polling()


if __name__ == "__main__":
    main()
