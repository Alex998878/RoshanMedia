import os
from datetime import datetime, timedelta, timezone

IRAN_TZ = timezone(timedelta(hours=3, minutes=30))
NEWSPAPER_DIR = os.path.join(os.path.dirname(__file__), "newspapers")


def generate_newspaper(articles: list[dict]) -> str:
    os.makedirs(NEWSPAPER_DIR, exist_ok=True)

    now = datetime.now(IRAN_TZ)
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")
    filename = f"roshan-media-{date_str}.html"
    filepath = os.path.join(NEWSPAPER_DIR, filename)

    sources = list(set(a["source"] for a in articles))
    video_count = len([a for a in articles if a.get("type") == "video"])
    text_count = len(articles) - video_count
    image_count = len([a for a in articles if a.get("image") or a.get("all_images")])

    article_html = ""
    for i, a in enumerate(articles[:30]):
        title_fa = a.get("title_fa", a["title"])
        summary_fa = a.get("summary_fa", a.get("summary", ""))
        source = a["source"]
        category = a.get("category", "ایران")
        is_video = a.get("type") == "video"
        image = a.get("image", "")
        video = a.get("video", "")
        published = a.get("published", "")
        author = a.get("author", source)
        full_content = a.get("full_content", summary_fa)
        all_images = a.get("all_images", [])
        if image and image not in all_images:
            all_images.insert(0, image)
        link = a.get("link", "")

        media_html = ""
        if is_video and video:
            if "youtube.com" in video or "youtu.be" in video:
                video_id = video.split("v=")[-1].split("&")[0] if "v=" in video else video.split("/")[-1]
                media_html = f"""
                <div class="article-media">
                    <iframe src="https://www.youtube.com/embed/{video_id}" frameborder="0" allowfullscreen></iframe>
                </div>
                """
            else:
                media_html = f"""
                <div class="article-media">
                    <video controls poster="{image}" preload="metadata">
                        <source src="{video}" type="video/mp4">
                    </video>
                </div>
                """
        elif image:
            media_html = f"""
            <div class="article-media">
                <img src="{image}" alt="{title_fa}" loading="lazy" onerror="this.style.display='none'">
            </div>
            """

        detail_images_html = ""
        if all_images:
            imgs = "".join([f'<img src="{img}" loading="lazy" onerror="this.style.display=\'none\'">' for img in all_images[:5]])
            detail_images_html = f"""
            <div class="detail-images">
                <span class="detail-label">🖼️ تصاویر منبع:</span>
                <div class="detail-images-grid">{imgs}</div>
            </div>
            """

        detail_video_html = ""
        if video:
            if "youtube.com" in video or "youtu.be" in video:
                vid_id = video.split("v=")[-1].split("&")[0] if "v=" in video else video.split("/")[-1]
                detail_video_html = f"""
                <div class="detail-video">
                    <span class="detail-label">🎬 ویدیو:</span>
                    <iframe src="https://www.youtube.com/embed/{vid_id}" frameborder="0" allowfullscreen></iframe>
                </div>
                """
            else:
                detail_video_html = f"""
                <div class="detail-video">
                    <span class="detail-label">🎬 ویدیو:</span>
                    <video controls preload="metadata">
                        <source src="{video}" type="video/mp4">
                    </video>
                </div>
                """

        article_html += f"""
        <div class="article {'video-article' if is_video else ''}" style="animation-delay: {i * 0.08}s">
            {media_html}
            <div class="article-content">
                <div class="article-top">
                    <span class="article-badge">{'🎬 ویدیو' if is_video else category}</span>
                    <span class="article-source">{source}</span>
                </div>
                <h2>{title_fa}</h2>
                <div class="article-body">
                    <p>{summary_fa}</p>
                </div>
                <button class="more-btn" onclick="toggleDetails('details-{i}')">
                    📖 اطلاعات بیشتر
                </button>
                <div class="article-details" id="details-{i}">
                    <div class="details-header">
                        <h3>📰 جزئیات کامل خبر</h3>
                        <span class="close-btn" onclick="toggleDetails('details-{i}')">✕</span>
                    </div>
                    <div class="details-content">
                        <div class="detail-row">
                            <span class="detail-label">📌 عنوان اصلی:</span>
                            <span class="detail-value">{a.get("title", title_fa)}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">🏢 منبع:</span>
                            <span class="detail-value">{source}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">✍️ نویسنده:</span>
                            <span class="detail-value">{author}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">📂 دسته‌بندی:</span>
                            <span class="detail-value">{category}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">🕐 زمان انتشار:</span>
                            <span class="detail-value">{published}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">🔗 لینک منبع:</span>
                            <span class="detail-value"><a href="{link}" style="color: var(--accent);">{link}</a></span>
                        </div>
                        {detail_images_html}
                        {detail_video_html}
                        <div class="detail-full">
                            <span class="detail-label">📄 متن کامل خبر از منبع اصلی:</span>
                            <p>{full_content}</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Roshan Media - اخبار ایران - {date_str}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700;900&display=swap');

:root {{
    --primary: #1a73e8;
    --primary-dark: #0d47a1;
    --accent: #00bcd4;
    --bg-dark: #0f0f0f;
    --bg-card: rgba(255,255,255,0.04);
    --text: #e8e8e8;
    --text-muted: #888;
    --border: rgba(255,255,255,0.08);
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

body {{
    font-family: 'Vazirmatn', system-ui, sans-serif;
    background: var(--bg-dark);
    color: var(--text);
    min-height: 100vh;
    line-height: 1.8;
}}

.header {{
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
    padding: 50px 20px 40px;
    text-align: center;
    position: relative;
    overflow: hidden;
}}

.header::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: 
        radial-gradient(circle at 20% 50%, rgba(255,255,255,0.1) 0%, transparent 50%),
        radial-gradient(circle at 80% 50%, rgba(255,255,255,0.05) 0%, transparent 50%);
}}

.header-content {{ position: relative; z-index: 1; }}

.logo {{
    font-size: 1em;
    color: rgba(255,255,255,0.8);
    letter-spacing: 8px;
    text-transform: uppercase;
    margin-bottom: 10px;
    font-weight: 300;
}}

.header h1 {{
    font-size: 3em;
    font-weight: 900;
    color: white;
    letter-spacing: 2px;
    margin-bottom: 15px;
    text-shadow: 0 4px 20px rgba(0,0,0,0.3);
}}

.header .meta {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
}}

.header .date {{ font-size: 1.3em; color: rgba(255,255,255,0.9); font-weight: 500; }}

.header .time-badge {{
    background: rgba(255,255,255,0.2);
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 1em;
    color: white;
    backdrop-filter: blur(10px);
}}

.header .subtitle {{ font-size: 1em; color: rgba(255,255,255,0.7); margin-top: 15px; font-weight: 300; }}
.header .tagline {{ font-size: 0.9em; color: rgba(255,255,255,0.5); margin-top: 8px; font-style: italic; }}

.stats-bar {{
    display: flex;
    justify-content: center;
    gap: 0;
    margin: 0 auto;
    max-width: 900px;
    background: rgba(0,0,0,0.4);
    border-radius: 16px;
    overflow: hidden;
    margin-top: -25px;
    position: relative;
    z-index: 2;
    box-shadow: 0 10px 40px rgba(0,0,0,0.5);
}}

.stat {{
    flex: 1;
    text-align: center;
    padding: 25px 20px;
    border-left: 1px solid rgba(255,255,255,0.1);
    transition: background 0.3s;
}}
.stat:first-child {{ border-left: none; }}
.stat:hover {{ background: rgba(255,255,255,0.05); }}
.stat-number {{ font-size: 2.2em; font-weight: 900; color: var(--accent); display: block; }}
.stat-label {{ font-size: 0.85em; color: var(--text-muted); margin-top: 5px; }}

.container {{ max-width: 1000px; margin: 0 auto; padding: 60px 20px 40px; }}
.section-title {{ font-size: 1.5em; font-weight: 700; color: var(--text); margin-bottom: 30px; padding-bottom: 15px; border-bottom: 3px solid var(--primary); display: inline-block; }}

.articles {{ display: flex; flex-direction: column; gap: 25px; }}

.article {{
    background: var(--bg-card);
    border-radius: 20px;
    overflow: hidden;
    border: 1px solid var(--border);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    animation: slideIn 0.6s ease-out forwards;
    opacity: 0;
    transform: translateY(20px);
}}
.article:hover {{ transform: translateY(-3px); border-color: rgba(26, 115, 232, 0.3); box-shadow: 0 20px 60px rgba(0,0,0,0.4); }}
.video-article {{ border: 1px solid rgba(0, 188, 212, 0.3); }}

.article-media {{ width: 100%; max-height: 400px; overflow: hidden; background: #000; }}
.article-media img {{ width: 100%; height: auto; max-height: 400px; object-fit: cover; display: block; }}
.article-media video {{ width: 100%; max-height: 400px; display: block; }}
.article-media iframe {{ width: 100%; height: 350px; border: none; }}

.article-content {{ padding: 30px; }}
.article-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }}
.article-badge {{ display: inline-block; background: var(--primary); color: white; padding: 5px 14px; border-radius: 20px; font-size: 0.8em; font-weight: 700; }}
.video-article .article-badge {{ background: linear-gradient(135deg, var(--accent), var(--primary)); }}
.article-source {{ font-size: 0.8em; color: var(--text-muted); font-weight: 500; }}
.article h2 {{ font-size: 1.4em; font-weight: 700; color: #fff; margin-bottom: 15px; line-height: 1.7; }}
.article-body {{ font-size: 1em; color: #bbb; line-height: 2; }}
.article-body p {{ margin-bottom: 10px; }}

.more-btn {{
    display: inline-block;
    background: transparent;
    border: 2px solid var(--primary);
    color: var(--primary);
    padding: 10px 25px;
    border-radius: 25px;
    font-size: 0.9em;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.3s ease;
    font-family: 'Vazirmatn', sans-serif;
    margin-top: 15px;
}}
.more-btn:hover {{ background: var(--primary); color: white; transform: scale(1.05); }}

.article-details {{
    display: none;
    margin-top: 20px;
    padding: 25px;
    background: rgba(0,0,0,0.3);
    border-radius: 15px;
    border: 1px solid var(--border);
    animation: slideDown 0.3s ease-out;
}}
.article-details.active {{ display: block; }}

@keyframes slideDown {{
    from {{ opacity: 0; transform: translateY(-10px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.details-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; padding-bottom: 15px; border-bottom: 1px solid var(--border); }}
.details-header h3 {{ font-size: 1.1em; color: var(--accent); }}
.close-btn {{ width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.1); border-radius: 50%; cursor: pointer; transition: background 0.3s; font-size: 0.9em; }}
.close-btn:hover {{ background: rgba(255,255,255,0.2); }}

.detail-row {{ display: flex; gap: 10px; margin-bottom: 12px; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }}
.detail-label {{ color: var(--text-muted); font-weight: 700; min-width: 120px; }}
.detail-value {{ color: var(--text); word-break: break-all; }}

.detail-images {{ margin-top: 20px; padding: 15px; background: rgba(0,0,0,0.2); border-radius: 12px; }}
.detail-images .detail-label {{ display: block; margin-bottom: 15px; color: var(--accent); }}
.detail-images-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 10px; }}
.detail-images-grid img {{ width: 100%; height: 150px; object-fit: cover; border-radius: 8px; border: 1px solid var(--border); }}

.detail-video {{ margin-top: 20px; padding: 15px; background: rgba(0,0,0,0.2); border-radius: 12px; }}
.detail-video .detail-label {{ display: block; margin-bottom: 10px; color: var(--accent); }}
.detail-video iframe {{ width: 100%; height: 300px; border: none; border-radius: 8px; }}
.detail-video video {{ width: 100%; max-height: 300px; border-radius: 8px; }}

.detail-full {{
    margin-top: 20px;
    padding: 20px;
    background: rgba(26, 115, 232, 0.1);
    border-radius: 12px;
    border-right: 4px solid var(--primary);
    max-height: 500px;
    overflow-y: auto;
}}
.detail-full .detail-label {{ display: block; margin-bottom: 10px; color: var(--accent); }}
.detail-full p {{ color: #ccc; line-height: 2; font-size: 0.95em; white-space: pre-wrap; }}

.footer {{ text-align: center; padding: 50px 20px; color: var(--text-muted); border-top: 1px solid var(--border); margin-top: 40px; }}
.footer p {{ margin: 5px 0; font-size: 0.9em; }}
.footer .brand {{ font-size: 1.5em; font-weight: 900; color: var(--primary); margin-bottom: 10px; letter-spacing: 2px; }}
.footer .tagline {{ font-size: 0.9em; color: var(--text-muted); font-style: italic; margin-bottom: 15px; }}

@keyframes slideIn {{ to {{ opacity: 1; transform: translateY(0); }} }}

@media (max-width: 768px) {{
    .header h1 {{ font-size: 2em; }}
    .header .meta {{ flex-direction: column; gap: 10px; }}
    .stats-bar {{ flex-direction: column; border-radius: 12px; }}
    .stat {{ border-left: none; border-bottom: 1px solid rgba(255,255,255,0.1); padding: 20px; }}
    .stat:last-child {{ border-bottom: none; }}
    .stat-number {{ font-size: 1.8em; }}
    .article-content {{ padding: 20px; }}
    .article h2 {{ font-size: 1.2em; }}
    .article-media iframe {{ height: 200px; }}
    .detail-row {{ flex-direction: column; gap: 5px; }}
    .detail-label {{ min-width: auto; }}
    .detail-images-grid {{ grid-template-columns: 1fr 1fr; }}
    .detail-video iframe {{ height: 200px; }}
}}
</style>
</head>
<body>

<div class="header">
    <div class="header-content">
        <div class="logo">⚡ ROSHAN MEDIA ⚡</div>
        <h1>اخبار ایران</h1>
        <div class="meta">
            <span class="date">{date_str}</span>
            <span class="time-badge">🕐 {time_str}</span>
        </div>
        <div class="subtitle">اخبار امروز از ۰۰:۰۰ تا {time_str} به وقت تهران</div>
        <div class="tagline">روزنامه دیجیتال هوشمند - قابل استفاده بدون اینترنت</div>
    </div>
</div>

<div class="stats-bar">
    <div class="stat">
        <span class="stat-number">{len(articles)}</span>
        <span class="stat-label">کل اخبار</span>
    </div>
    <div class="stat">
        <span class="stat-number">{text_count}</span>
        <span class="stat-label">خبر</span>
    </div>
    <div class="stat">
        <span class="stat-number">{video_count}</span>
        <span class="stat-label">ویدیو</span>
    </div>
    <div class="stat">
        <span class="stat-number">{image_count}</span>
        <span class="stat-label">تصویر</span>
    </div>
    <div class="stat">
        <span class="stat-number">{len(sources)}</span>
        <span class="stat-label">منبع</span>
    </div>
</div>

<div class="container">
    <h3 class="section-title">📰 آخرین اخبار</h3>
    <div class="articles">
        {article_html}
    </div>
</div>

<div class="footer">
    <div class="brand">⚡ ROSHAN MEDIA ⚡</div>
    <div class="tagline">روزنامه دیجیتال هوشمند ایران</div>
    <p>اخبار امروز | {date_str} | ساعت {time_str} به وقت تهران</p>
    <p style="margin-top: 10px; font-size: 0.85em;">
        📱 قابل استفاده بدون اینترنت | وزن کم | اشتراک‌گذاری آسان
    </p>
    <p style="margin-top: 15px; font-size: 0.75em; color: #444;">
        طراحی شده برای دسترسی به اخبار در شرایط قطعی اینترنت
    </p>
</div>

<script>
function toggleDetails(id) {{
    var el = document.getElementById(id);
    el.classList.toggle('active');
}}
</script>

</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
