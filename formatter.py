SOURCE_EMOJI = {
    "Reuters": "🔴",
    "BBC": "🟣",
    "Al Jazeera": "🟠",
    "AP News": "🔵",
    "Iran International": "🇮🇷",
    "VOA": "🟡",
    "Netblocks": "🌐",
    "Iran Military": "⚔️",
    "Combat Footage": "💥",
    "Iran News": "🎬",
}


def format_message(article: dict, channel_id: str) -> str:
    emoji = SOURCE_EMOJI.get(article["source"], "📰")
    title_fa = article.get("title_fa", article["title"])
    summary_fa = article.get("summary_fa", "")
    category = article.get("category", "ایران")
    link = article["link"]
    is_video = article.get("type") == "video"

    lines = []
    if is_video:
        lines.append(f"🎬 <b>{article['source']}</b> | ویدیو")
    else:
        lines.append(f"{emoji} <b>{article['source']}</b>")
    lines.append("")
    lines.append(f"📌 <b>{title_fa}</b>")
    lines.append("")
    if summary_fa:
        lines.append(summary_fa.replace("<", "&lt;").replace(">", "&gt;"))
        lines.append("")
    lines.append(f"🔗 <a href=\"{link}\">{link[:50]}...</a>")
    lines.append("")
    lines.append("━━━━━━━━━━━━━━━━━")
    if is_video:
        lines.append(f"🏷️ #ویدیو #جنگ_ایران")
    else:
        lines.append(f"🏷️ #{category} #ایران")
    lines.append("")
    lines.append(f"⚡ Roshan Media")
    lines.append(f"@{channel_id}")

    return "\n".join(lines)
