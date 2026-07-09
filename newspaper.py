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

    article_html = ""
    for i, a in enumerate(articles[:20]):
        title_fa = a.get("title_fa", a["title"])
        summary_fa = a.get("summary_fa", a.get("summary", ""))
        source = a["source"]
        link = a["link"]
        category = a.get("category", "ایران")
        is_video = a.get("type") == "video"

        article_html += f"""
        <div class="article {'video-article' if is_video else ''}" style="animation-delay: {i * 0.1}s">
            <div class="article-badge">{'🎬 ویدیو' if is_video else category}</div>
            <h2>{title_fa}</h2>
            <p class="source">{source}</p>
            <p class="summary">{summary_fa[:300]}</p>
            <a href="{link}" class="read-more">ادامه مطلب →</a>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>اخبار ایران - {date_str}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700;900&display=swap');

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

body {{
    font-family: 'Vazirmatn', sans-serif;
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
    color: #e0e0e0;
    min-height: 100vh;
    overflow-x: hidden;
}}

.header {{
    background: linear-gradient(135deg, #c41e3a 0%, #8b0000 100%);
    padding: 40px 20px;
    text-align: center;
    position: relative;
    overflow: hidden;
}}

.header::before {{
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
    animation: rotate 20s linear infinite;
}}

@keyframes rotate {{
    0% {{ transform: rotate(0deg); }}
    100% {{ transform: rotate(360deg); }}
}}

.header h1 {{
    font-size: 3em;
    font-weight: 900;
    color: white;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
    position: relative;
    z-index: 1;
}}

.header .date {{
    font-size: 1.2em;
    color: rgba(255,255,255,0.8);
    margin-top: 10px;
    position: relative;
    z-index: 1;
}}

.header .subtitle {{
    font-size: 1em;
    color: rgba(255,255,255,0.6);
    margin-top: 5px;
    position: relative;
    z-index: 1;
}}

.container {{
    max-width: 1200px;
    margin: 0 auto;
    padding: 40px 20px;
}}

.stats {{
    display: flex;
    justify-content: center;
    gap: 40px;
    margin-bottom: 40px;
    flex-wrap: wrap;
}}

.stat {{
    text-align: center;
    animation: fadeInUp 0.6s ease-out;
}}

.stat-number {{
    font-size: 2.5em;
    font-weight: 900;
    color: #c41e3a;
}}

.stat-label {{
    font-size: 0.9em;
    color: #888;
}}

.articles {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 30px;
}}

.article {{
    background: rgba(255,255,255,0.05);
    border-radius: 16px;
    padding: 30px;
    border: 1px solid rgba(255,255,255,0.1);
    transition: all 0.3s ease;
    animation: fadeInUp 0.6s ease-out forwards;
    opacity: 0;
    transform: translateY(30px);
    position: relative;
    overflow: hidden;
}}

.article::before {{
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #c41e3a, #ff6b6b);
    transform: scaleX(0);
    transition: transform 0.3s ease;
}}

.article:hover {{
    transform: translateY(-5px);
    border-color: rgba(196, 30, 58, 0.5);
    box-shadow: 0 20px 40px rgba(0,0,0,0.3);
}}

.article:hover::before {{
    transform: scaleX(1);
}}

.video-article {{
    border: 2px solid rgba(255, 107, 107, 0.3);
    background: linear-gradient(135deg, rgba(255,107,107,0.1) 0%, rgba(196,30,58,0.1) 100%);
}}

.article-badge {{
    display: inline-block;
    background: #c41e3a;
    color: white;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8em;
    font-weight: 700;
    margin-bottom: 15px;
}}

.video-article .article-badge {{
    background: linear-gradient(135deg, #ff6b6b, #c41e3a);
}}

.article h2 {{
    font-size: 1.3em;
    font-weight: 700;
    color: #fff;
    margin-bottom: 10px;
    line-height: 1.6;
}}

.source {{
    font-size: 0.85em;
    color: #c41e3a;
    font-weight: 700;
    margin-bottom: 15px;
}}

.summary {{
    font-size: 0.95em;
    color: #aaa;
    line-height: 1.8;
    margin-bottom: 20px;
}}

.read-more {{
    display: inline-block;
    color: #c41e3a;
    text-decoration: none;
    font-weight: 700;
    transition: all 0.3s ease;
    padding: 8px 20px;
    border: 2px solid #c41e3a;
    border-radius: 25px;
}}

.read-more:hover {{
    background: #c41e3a;
    color: white;
}}

.footer {{
    text-align: center;
    padding: 40px;
    color: #666;
    border-top: 1px solid rgba(255,255,255,0.1);
    margin-top: 40px;
}}

@keyframes fadeInUp {{
    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

@keyframes pulse {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.5; }}
}}

.live-dot {{
    display: inline-block;
    width: 10px;
    height: 10px;
    background: #c41e3a;
    border-radius: 50%;
    animation: pulse 1.5s infinite;
    margin-left: 8px;
}}

@media (max-width: 768px) {{
    .header h1 {{ font-size: 2em; }}
    .articles {{ grid-template-columns: 1fr; }}
    .stats {{ gap: 20px; }}
    .stat-number {{ font-size: 1.8em; }}
}}
</style>
</head>
<body>

<div class="header">
    <h1>اخبار ایران</h1>
    <div class="date">{date_str} | ساعت {time_str} <span class="live-dot"></span></div>
    <div class="subtitle">اخبار امروز از ۰۰:۰۰ تا {time_str} به وقت ایران</div>
</div>

<div class="container">
    <div class="stats">
        <div class="stat">
            <div class="stat-number">{len(articles)}</div>
            <div class="stat-label">اخبار امروز</div>
        </div>
        <div class="stat">
            <div class="stat-number">{len(set(a['source'] for a in articles))}</div>
            <div class="stat-label">منبع خبری</div>
        </div>
        <div class="stat">
            <div class="stat-number">{len([a for a in articles if a.get('type') == 'video'])}</div>
            <div class="stat-label">ویدیو</div>
        </div>
    </div>

    <div class="articles">
        {article_html}
    </div>
</div>

<div class="footer">
    <p>🤖 این روزنامه توسط ربات اخبار ایران تولید شده است</p>
    <p>ساعت تولید: {time_str} به وقت تهران</p>
</div>

</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
