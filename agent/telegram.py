"""Sends stories to the DLKTV team Telegram group."""
import html

import requests

from . import config

API = "https://api.telegram.org/bot{token}/{method}"


def _call(method, data=None, files=None):
    r = requests.post(API.format(token=config.TELEGRAM_BOT_TOKEN, method=method), data=data, files=files, timeout=60)
    js = r.json()
    new_id = (js.get("parameters") or {}).get("migrate_to_chat_id")
    if not js.get("ok") and new_id and data:
        # the group was upgraded to a supergroup (e.g. after adding an admin): Telegram gives its new ID
        print(f"Telegram group moved to new ID {new_id}: update TEAM_CHAT_ID in agent/config.py", flush=True)
        config.TELEGRAM_CHAT_ID = str(new_id)
        data = {**data, "chat_id": str(new_id)}
        for fobj in (files or {}).values():
            fobj.seek(0)
        r = requests.post(API.format(token=config.TELEGRAM_BOT_TOKEN, method=method), data=data, files=files, timeout=60)
        js = r.json()
    if not js.get("ok"):
        raise RuntimeError(f"Telegram {method}: {js.get('description')}")
    return js["result"]


def post_text(story):
    """The ready-to-copy post (what the team publishes)."""
    lines = []
    if story["breaking"]:
        lines.append("🔴 عاجل")
    lines.append(story["title"])
    lines.append("")
    lines.append(story["caption"])
    if config.SHOW_SOURCE_LINE:
        lines.append("المصدر: " + "، ".join(story["outlets"]))
    lines.append("")
    lines.append(" ".join(story["hashtags"]))
    return "\n".join(lines)


def notes_html(story):
    """Internal notes for the editor (not for publishing)."""
    if story["confirmed"]:
        status = f"✅ مؤكد من {len(story['outlets'])} مصادر: " + "، ".join(story["outlets"])
    else:
        status = f"⚠️ غير مؤكد — مصدر واحد: {story['outlets'][0]}"
    parts = ["<b>📋 ملاحظات للمحرر (لا تُنشر)</b>", html.escape(status)]
    if story["links"]:
        parts.append("🔗 المصادر: " + " · ".join(f'<a href="{html.escape(u)}">{i + 1}</a>' for i, u in enumerate(story["links"])))
    if story["source_images"]:
        parts.append("📷 صورة المصدر (للمراجعة فقط): " + " · ".join(
            f'<a href="{html.escape(u)}">صورة {i + 1}</a>' for i, u in enumerate(story["source_images"])))
    parts.append("🖼️ الصورة الحالية: " + (f"من مكتبة DLKTV ({html.escape(story['image'])})" if story.get("image")
                                            else "تعبيرية بالذكاء الاصطناعي" if story.get("ai_image") else "خلفية التصنيف"))
    return "\n".join(parts)


def send_story(story, image_path):
    with open(image_path, "rb") as f:
        msg = _call("sendPhoto", data={"chat_id": config.TELEGRAM_CHAT_ID, "caption": post_text(story)[:1024]},
                    files={"photo": f})
    _call("sendMessage", data={"chat_id": config.TELEGRAM_CHAT_ID, "text": notes_html(story), "parse_mode": "HTML",
                               "disable_web_page_preview": "true", "reply_to_message_id": msg["message_id"]})


def send_text(text):
    _call("sendMessage", data={"chat_id": config.TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML",
                               "disable_web_page_preview": "true"})
