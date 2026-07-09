import os
from datetime import datetime, timedelta, timezone

IRAN_TZ = timezone(timedelta(hours=3, minutes=30))
NEWSPAPER_DIR = os.path.join(os.path.dirname(__file__), "newspapers")


def generate_newspaper(articles: list[dict]) -> str:
    os.makedirs(NEWSPAPER_DIR, exist_ok=True)

    now = datetime.now(IRAN_TZ)
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")
    filename = f"iran-news-{date_str}.html"
    filepath = os.path.join(NEWSPAPER_DIR, filename)

    sources = list(set(a["source"] for a in articles))
    video_count = len([a for a in articles if a.get("type") == "video"])
    text_count = len(articles) - video_count

    article_html = ""
    for i, a in enumerate(articles[:30]):
        title_fa = a.get("title_fa", a["title"])
        summary_fa = a.get("summary_fa", a.get("summary", ""))
        source = a["source"]
        category = a.get("category", "ایران")
        is_video = a.get("type") == "video"
        link = a.get("link", "")

        article_html += f"""
        <div class="article {'video-article' if is_video else ''}" style="animation-delay: {i * 0.08}s">
            <div class="article-top">
                <span class="article-badge">{'🎬 ویدیو' if is_video else category}</span>
                <span class="article-source">{source}</span>
            </div>
            <h2>{title_fa}</h2>
            <div class="article-body">
                <p>{summary_fa}</p>
            </div>
            {"<div class='video-link'>🎬 لینک ویدیو: " + link + "</div>" if is_video and link else ""}
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>اخبار ایران - {date_str}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700;900&display=swap');

:root {{
    --primary: #c41e3a;
    --primary-dark: #8b0000;
    --accent: #ff6b6b;
    --bg-dark: #0a0a0a;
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
    padding: 60px 20px 50px;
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
    animation: shimmer 8s ease-in-out infinite alternate;
}}

@keyframes shimmer {{
    0% {{ opacity: 0.5; }}
    100% {{ opacity: 1; }}
}}

.header-content {{
    position: relative;
    z-index: 1;
}}

.header h1 {{
    font-size: 3.5em;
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

.header .date {{
    font-size: 1.3em;
    color: rgba(255,255,255,0.9);
    font-weight: 500;
}}

.header .time-badge {{
    background: rgba(255,255,255,0.2);
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 1em;
    color: white;
    backdrop-filter: blur(10px);
}}

.header .subtitle {{
    font-size: 1em;
    color: rgba(255,255,255,0.7);
    margin-top: 15px;
    font-weight: 300;
}}

.stats-bar {{
    display: flex;
    justify-content: center;
    gap: 0;
    margin: 0 auto;
    max-width: 800px;
    background: rgba(0,0,0,0.3);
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

.stat-number {{
    font-size: 2.2em;
    font-weight: 900;
    color: var(--accent);
    display: block;
}}

.stat-label {{
    font-size: 0.85em;
    color: var(--text-muted);
    margin-top: 5px;
}}

.container {{
    max-width: 1000px;
    margin: 0 auto;
    padding: 60px 20px 40px;
}}

.section-title {{
    font-size: 1.5em;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 30px;
    padding-bottom: 15px;
    border-bottom: 3px solid var(--primary);
    display: inline-block;
}}

.articles {{
    display: flex;
    flex-direction: column;
    gap: 20px;
}}

.article {{
    background: var(--bg-card);
    border-radius: 20px;
    padding: 35px;
    border: 1px solid var(--border);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    animation: slideIn 0.6s ease-out forwards;
    opacity: 0;
    transform: translateY(20px);
    position: relative;
    overflow: hidden;
}}

.article::after {{
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 4px;
    height: 0;
    background: linear-gradient(180deg, var(--primary), var(--accent));
    transition: height 0.4s ease;
}}

.article:hover {{
    transform: translateY(-3px);
    border-color: rgba(196, 30, 58, 0.3);
    box-shadow: 0 20px 60px rgba(0,0,0,0.4);
    background: rgba(255,255,255,0.06);
}}

.article:hover::after {{
    height: 100%;
}}

.video-article {{
    background: linear-gradient(135deg, rgba(255,107,107,0.08) 0%, rgba(196,30,58,0.08) 100%);
    border: 1px solid rgba(255, 107, 107, 0.2);
}}

.article-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
}}

.article-badge {{
    display: inline-block;
    background: var(--primary);
    color: white;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 0.8em;
    font-weight: 700;
}}

.video-article .article-badge {{
    background: linear-gradient(135deg, var(--accent), var(--primary));
}}

.article-source {{
    font-size: 0.8em;
    color: var(--text-muted);
    font-weight: 500;
}}

.article h2 {{
    font-size: 1.4em;
    font-weight: 700;
    color: #fff;
    margin-bottom: 15px;
    line-height: 1.7;
}}

.article-body {{
    font-size: 1em;
    color: #bbb;
    line-height: 2;
}}

.article-body p {{
    margin-bottom: 10px;
}}

.video-link {{
    margin-top: 15px;
    padding: 10px 15px;
    background: rgba(255,107,107,0.1);
    border-radius: 10px;
    font-size: 0.85em;
    color: var(--accent);
    word-break: break-all;
}}

.footer {{
    text-align: center;
    padding: 50px 20px;
    color: var(--text-muted);
    border-top: 1px solid var(--border);
    margin-top: 40px;
}}

.footer p {{
    margin: 5px 0;
    font-size: 0.9em;
}}

.footer .brand {{
    font-size: 1.2em;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 10px;
}}

@keyframes slideIn {{
    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

@media (max-width: 768px) {{
    .header h1 {{ font-size: 2.2em; }}
    .header .meta {{ flex-direction: column; gap: 10px; }}
    .stats-bar {{ flex-direction: column; border-radius: 12px; }}
    .stat {{ border-left: none; border-bottom: 1px solid rgba(255,255,255,0.1); padding: 20px; }}
    .stat:last-child {{ border-bottom: none; }}
    .stat-number {{ font-size: 1.8em; }}
    .article {{ padding: 25px; }}
    .article h2 {{ font-size: 1.2em; }}
}}
</style>
</head>
<body>

<div class="header">
    <div class="header-content">
        <h1>اخبار ایران</h1>
        <div class="meta">
            <span class="date">{date_str}</span>
            <span class="time-badge">🕐 {time_str}</span>
        </div>
        <div class="subtitle">اخبار امروز از ۰۰:۰۰ تا {time_str} به وقت تهران</div>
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
    <div class="brand">🇮🇷 اخبار ایران</div>
    <p>روزنامه هوشمند اخبار ایران</p>
    <p>تولید شده در {time_str} به وقت تهران | {date_str}</p>
    <p style="margin-top: 15px; font-size: 0.8em; color: #555;">
        این روزنامه برای استفاده آفلاین طراحی شده است
    </p>
</div>

</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
